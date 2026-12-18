"""The sixty first-wave designs. Variant numbers are local to each family."""

from functools import partial

from .primitives import Model
from . import priority_landmarks as landmarks
from . import priority_buildings as buildings


# Names double as concise, visible distinguishing cues in navigation prompts.
FAMILIES = (
    ("agriculture", landmarks.windmill, (
        ("plains", "octagonal_windmill", (17, 25, 15)),
        ("savanna", "red_brick_windmill", (17, 23, 15)),
        ("taiga", "timber_frame_windmill", (13, 23, 13)),
    )),
    ("landmark", landmarks.clock_tower, (
        ("plains", "gothic_clock_tower", (13, 35, 13)),
        ("desert", "green_domed_clock_tower", (13, 29, 13)),
        ("taiga", "red_brick_clock_tower", (15, 28, 13)),
    )),
    ("landmark", landmarks.water_tower, (
        ("plains", "wooden_water_tower", (13, 25, 13)),
        ("savanna", "spherical_water_tower", (13, 24, 13)),
        ("snowy", "brick_water_tower", (13, 27, 13)),
    )),
    ("landmark", landmarks.lighthouse, (
        ("plains", "red_and_white_lighthouse", (17, 32, 17)),
        ("snowy", "black_and_white_lighthouse", (15, 35, 15)),
        ("desert", "sandstone_lighthouse", (13, 30, 13)),
    )),
    ("chinese", landmarks.pavilion, (
        ("plains", "red_pillar_chinese_pavilion", (11, 12, 11)),
        ("taiga", "octagonal_chinese_pavilion", (13, 15, 13)),
        ("savanna", "waterside_chinese_pavilion", (13, 11, 11)),
    )),
    ("chinese", landmarks.archway, (
        ("plains", "white_stone_chinese_archway", (15, 14, 7)),
        ("taiga", "five_roof_chinese_archway", (15, 16, 9)),
        ("desert", "single_span_chinese_archway", (11, 13, 7)),
    )),
    ("road_structure", landmarks.city_gate, (
        ("plains", "red_roofed_city_gate", (19, 21, 13)),
        ("taiga", "twin_tower_city_gate", (21, 18, 13)),
        ("desert", "sandstone_city_gate", (21, 16, 11), 6),
    )),
    ("landmark", landmarks.statue, (
        ("plains", "knight_statue", (7, 11, 7)),
        ("desert", "interlocking_ring_statue", (7, 10, 7)),
        ("taiga", "eagle_statue", (11, 16, 11)),
    )),
    ("prop", landmarks.flower_bed, (
        ("plains", "fountain_flower_bed", (7, 4, 7)),
        ("taiga", "tiered_rose_flower_bed", (9, 6, 5)),
        ("savanna", "hedged_flower_bed", (9, 6, 9)),
    )),
    ("landmark", landmarks.monument, (
        ("plains", "obelisk_monument", (13, 27, 13)),
        ("desert", "triumphal_arch_monument", (15, 20, 11)),
        ("snowy", "torch_monument", (15, 22, 15)),
    )),
    ("education", buildings.school, (
        ("plains", "courtyard_school", (25, 15, 21)),
        ("taiga", "blue_roofed_school", (23, 17, 19)),
        ("savanna", "columned_school", (23, 17, 17)),
    )),
    ("public", buildings.hospital, (
        ("plains", "white_hospital", (21, 17, 17)),
        ("desert", "turquoise_glass_hospital", (23, 18, 19)),
        ("snowy", "red_roofed_hospital", (19, 16, 17)),
    )),
    ("public", buildings.fire_station, (
        ("plains", "towered_red_fire_station", (21, 22, 17), 16),
        ("taiga", "modern_fire_station", (19, 16, 15), 15),
        ("savanna", "brick_fire_station", (21, 17, 17)),
    )),
    ("commercial", buildings.supermarket, (
        ("plains", "yellow_and_blue_supermarket", (21, 11, 17)),
        ("desert", "striped_awning_supermarket", (19, 10, 15)),
        ("taiga", "gabled_supermarket", (21, 13, 19)),
    )),
    ("transport", buildings.gas_station, (
        ("plains", "red_canopy_gas_station", (21, 10, 17)),
        ("savanna", "blue_canopy_gas_station", (19, 12, 19)),
        ("desert", "vintage_gas_station", (17, 11, 15)),
    )),
    ("transport", buildings.bus_stop, (
        ("plains", "glass_bus_stop", (9, 6, 5)),
        ("taiga", "wooden_bus_stop", (9, 6, 6)),
        ("plains", "twin_platform_bus_station", (17, 9, 13)),
    )),
    ("sports", buildings.basketball_court, (
        ("plains", "red_and_green_basketball_court", (19, 10, 27)),
        ("savanna", "blue_and_orange_basketball_court", (17, 9, 23)),
        ("taiga", "covered_basketball_court", (19, 12, 25)),
    )),
    ("agriculture", buildings.greenhouse, (
        ("plains", "gabled_greenhouse", (15, 11, 17)),
        ("snowy", "arched_greenhouse", (17, 12, 19)),
        ("taiga", "twin_span_greenhouse", (17, 10, 17)),
    )),
    ("agriculture", buildings.barn, (
        ("plains", "red_gambrel_barn", (15, 15, 19)),
        ("savanna", "silo_barn", (19, 16, 21), 7),
        ("taiga", "timber_barn", (19, 14, 19), 7),
    )),
    ("industrial", buildings.factory, (
        ("plains", "sawtooth_roof_factory", (23, 25, 21)),
        ("desert", "twin_hall_factory", (25, 18, 21)),
        ("taiga", "twin_chimney_factory", (23, 23, 21)),
    )),
)


def models():
    for category, draw, variants in FAMILIES:
        subcategory = draw.__name__
        for v, (style, slug, size, *entrance) in enumerate(variants):
            prop = category == "prop" or (subcategory in {"statue", "bus_stop"} and v < 2)
            yield Model(category, subcategory, style, slug, size, 1,
                        partial(draw, v=v), entry_x=entrance[0] if entrance else None, prop=prop)
