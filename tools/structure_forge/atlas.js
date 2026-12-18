// Orthographic rendering in block coordinates. Local Y is always up.
const tex = new Map();
const texturesReady = Promise.all(Object.entries(db.textures).map(async ([key,source])=>{
  const img=new Image();
  img.src="data:image/png;base64,"+source;
  await img.decode();
  const tile=document.createElement("canvas");
  tile.width=img.width;tile.height=img.height;
  const ctx=tile.getContext("2d");
  ctx.drawImage(img,0,0);
  const base=key.split("@")[0];
  let tint=/water_still|water_flow/.test(base)?"#4489ed":/leaves/.test(base)?"#70a54d":
    /^(grass_block_top|grass|fern|tall_grass_top|tall_grass_bottom|vine|lily_pad)$/.test(base)?"#8bc455":"";
  if(tint){
    ctx.globalCompositeOperation="multiply";ctx.fillStyle=tint;ctx.fillRect(0,0,tile.width,tile.height);
    ctx.globalCompositeOperation="destination-in";ctx.drawImage(img,0,0);
  }
  tex.set(key,[tile]);
}));
const sums=new Map();
const coordKey=(x,y,z)=>x+64*y+4096*z;
const fullBox=b=>b.slice(0,3).every(t=>t===0)&&b.slice(3,6).every(t=>t===16);
for (const mat of db.materials){
  mat.clear=/glass|leaves|ice|water|slime|honey_block|grate/.test(mat.name);
  mat.solid=!mat.clear&&mat.boxes.length===1&&fullBox(mat.boxes[0]);
}
function unpack(m) {
  if (sums.has(m.id)) return sums.get(m.id);
  const raw=atob(m.data),vox=[],cells=new Map(),counts=new Map();
  for(let i=0;i<raw.length;i+=5){
    const x=raw.charCodeAt(i), y=raw.charCodeAt(i+1), z=raw.charCodeAt(i+2);
    const mat=db.materials[raw.charCodeAt(i+3)+256*raw.charCodeAt(i+4)];
    vox.push({x,y,z,mat});cells.set(coordKey(x,y,z),mat);
    counts.set(mat.zh,(counts.get(mat.zh)||0)+1);
  }
  const parsed={vox,cells,counts:[...counts].sort((a,b)=>b[1]-a[1])};
  if(sums.size>=10)sums.delete(sums.keys().next().value);
  sums.set(m.id,parsed);
  return parsed;
}
const cardinal=[[0,1],[1,0],[0,-1],[-1,0]];
function renderModel(canvas,m,mode="iso",turn=m.face,layer=m.y) {
  const ctx=canvas.getContext("2d");
  const {width:W,height:H}=canvas;
  ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,W,H);
  ctx.imageSmoothingEnabled=false;
  const parsed=unpack(m);
  const {cells,vox}=parsed;
  const [sx,sy,sz]=m.size;
  const isLayer=mode==="layer";
  const iso=mode==="iso",front=mode==="front"||mode==="side";
  if (mode==="side") turn=(turn+1)%4;
  if (isLayer) turn=0;
  const [dx,dz]=cardinal[turn];
  const ca=.81915,sa=.57358,sp=.445,cp=.89553;
  function plane(x,y,z){
    const u=x*dz-z*dx, v=x*dx+z*dz;
    if(iso)return [u*ca-v*sa,(u*sa+v*ca)*sp-y*cp];
    if(front)return [u,-y];
    return [u,v];
  }
  let minX=Infinity,maxX=-Infinity,minY=Infinity,maxY=-Infinity;
  for(const x of [0,sx])for(const y of [0,sy])for(const z of [0,sz]){
    const [i,j]=plane(x,y,z);
    minX=Math.min(i,minX);maxX=Math.max(i,maxX);minY=Math.min(j,minY);maxY=Math.max(j,maxY);
  }
  const k=Math.min(W*.87/(maxX-minX),H*(isLayer ? .81 : .88)/(maxY-minY));
  const X=(W-(maxX+minX)*k)/2,Y=(H-(maxY+minY)*k)/2+(isLayer?H*.012:0);
  function p(x,y,z){
    const [u,v]=plane(x,y,z);return [X+u*k,Y+v*k];
  }
  function polygon(points,fill,stroke){
    ctx.setTransform(1,0,0,1,0,0);ctx.beginPath();
    points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();
    if(fill){ctx.fillStyle=fill;ctx.fill()}
    if(stroke){ctx.strokeStyle=stroke;ctx.stroke()}
  }
  if(iso){
    ctx.lineWidth=Math.max(1,W/650);
    const quad=[p(0,0,0),p(sx,0,0),p(sx,0,sz),p(0,0,sz)];
    polygon(quad,"#d5dfd575","#9aafaa60");
    ctx.save();ctx.filter="blur("+Math.max(2,W/135)+"px)";
    const pad=.15;
    const shade=document.createElement("canvas");shade.width=W;shade.height=H;
    const g=shade.getContext("2d");g.fillStyle="#25342a";
    const footprint=new Set();
    for(const {x,y,z} of vox){
      if(y>m.y+1||footprint.has(x+64*z))continue;
      footprint.add(x+64*z);
      g.beginPath();g.moveTo(...p(x-pad,0,z-pad));g.lineTo(...p(x+1+pad,0,z-pad));
      g.lineTo(...p(x+1+pad,0,z+1+pad));g.lineTo(...p(x-pad,0,z+1+pad));g.fill();
    }
    ctx.globalAlpha=.31;ctx.drawImage(shade,k*.12,k*.14);ctx.restore();
  }
  function face(key,a,b,c,shade){
    if(!key)return;
    const tiles=tex.get(key);
    ctx.setTransform(b[0]-a[0],b[1]-a[1],c[0]-a[0],c[1]-a[1],a[0],a[1]);
    if(tiles){
      if(!tiles[shade]){
        const tile=tiles[0].cloneNode(),dark=tile.getContext("2d");
        dark.drawImage(tiles[0],0,0);
        dark.globalCompositeOperation="source-atop";
        dark.fillStyle="rgba(10,21,31,"+shade+")";dark.fillRect(0,0,tile.width,tile.height);
        tiles[shade]=tile;
      }
      ctx.drawImage(tiles[shade],-.006,-.006,1.012,1.012);
    }else{ctx.fillStyle="#a6acac";ctx.fillRect(0,0,1,1)}
  }
  function side(dir,x0,y0,z0,x1,y1,z1,b,shade){
    const key=b[[6,7,9,10][dir]];
    if(dir===0) face(key,p(x0,y1,z1),p(x1,y1,z1),p(x0,y0,z1),shade);
    if(dir===1) face(key,p(x1,y1,z1),p(x1,y1,z0),p(x1,y0,z1),shade);
    if(dir===2) face(key,p(x1,y1,z0),p(x0,y1,z0),p(x1,y0,z0),shade);
    if(dir===3) face(key,p(x0,y1,z0),p(x0,y1,z1),p(x0,y0,z0),shade);
  }
  function depth(x,y,z){
    return iso?(dx+dz)*x+(dz-dx)*z+y:front?dx*x+dz*z:y;
  }
  const list=isLayer?vox.filter(v=>v.y===layer):vox.slice().sort((a,b)=>depth(a.x-b.x,a.y-b.y,a.z-b.z));
  for(const {x,y,z,mat} of list){
    const hide=adj=>adj&&(adj.solid||(mat.clear&&mat===adj));
    const visibleTop=!front&&(isLayer||!hide(cells.get(coordKey(x,y+1,z))));
    const visibleFront=(iso||front)&&!hide(cells.get(coordKey(x+dx,y,z+dz)));
    const visibleSide=iso&&!hide(cells.get(coordKey(x+dz,y,z-dx)));
    if(mat.solid&&!visibleTop&&!visibleFront&&!visibleSide)continue;
    const boxes=mat.boxes.length===1?mat.boxes:mat.boxes.slice().sort((a,b)=>depth(
      a[0]+a[3]-b[0]-b[3],a[1]+a[4]-b[1]-b[4],a[2]+a[5]-b[2]-b[5]));
    for(const b of boxes){
      const l=x+b[0]/16,r=x+b[3]/16,lo=y+b[1]/16,t=y+b[4]/16,n=z+b[2]/16,s=z+b[5]/16;
      if(visibleFront||(!mat.solid&&(iso||front)))side(turn,l,lo,n,r,t,s,b,iso ? .105 : 0);
      if(visibleSide||(!mat.solid&&iso))side((turn+1)%4,l,lo,n,r,t,s,b,.32);
      if(visibleTop||(!mat.solid&&!front)){
        const top=b[8]||(isLayer?b.slice(6).find(Boolean):null);
        face(top,p(l,t,n),p(r,t,n),p(l,t,s),0);
      }
    }
  }
  ctx.setTransform(1,0,0,1,0,0);
  if(isLayer){
    ctx.font=Math.min(k*.62,40)+"px monospace";ctx.textAlign="center";ctx.fillStyle="#38534b";
    ctx.lineWidth=2.5;ctx.strokeStyle="rgba(48,78,72,.35)";ctx.beginPath();
    for(let i=0;i<=sx;i++){
      ctx.moveTo(X+i*k,Y);ctx.lineTo(X+i*k,Y+k*sz);
      if(i<sx)ctx.fillText(i,X+(i+.5)*k,Y-10);
    }
    for(let i=0;i<=sz;i++){
      ctx.moveTo(X,Y+i*k);ctx.lineTo(X+k*sx,Y+i*k);
      if(i<sz)ctx.fillText(i,X-40,Y+(i+.62)*k);
    }
    ctx.stroke();
    return {X,Y,k,cells};
  }
}
