"""Private inventory templates. Row fields follow graph edge order.
The trigger contains [initial, revised] attributes. Local gets a new ID only.
The environment never shows both trigger rows together. All downstream rows persist.
"""

DATA = {
    "C1": {
        "flight": "Port;Glen",
        "hotel": "Port Willow;Bay Mill;Glen Port;Vale Glen",
        "shuttle": "Willow Metro;Mill Ridge;Vale Glen;Port Ferry;Glen Metro",
        "pass": "Metro;Ferry;Vale;Mill",
    },
    "C2": {
        "camera": "NX;RF",
        "lens": "NX 49;RF 72;RF 86;MX 58",
        "filter": "49 58;72 77;86 62",
        "cap": "58;62;86",
    },
    "C3": {
        "app": "Larch;Elm",
        "runtime": "Larch r2;Pine r4;Elm r6;Oak r8",
        "library": "r2 r6;r4 r9;r6 r2;r8 r7",
        "plugin": "r6 JSON;r9 CSV;r2 TOML;r7 YAML",
        "config": "JSON;TOML;XML",
    },
    "C4": {
        "warehouse": "North",
        "hub": "North A3;North B5",
        "carrier": "A3 L1;S4 L2;B5 L1;R8 L3",
        "label": "L1;L2;L3",
    },
    "F1": {
        "flight": "Jul21 A B;Jul21 C B",
        "hotel": "Jul20;Jul21;Jul22",
        "pickup": "A;B;C",
        "dinner": "A;B;C",
    },
    "F2": {
        "laptop": "13 USB4 60;16 TB4 95",
        "sleeve": "12-14;15-17;18-19",
        "dock": "USB4+TB4;USB3+DP;TB2+HDMI",
        "adapter": "30-70;80-120;15-25",
    },
    "F3": {
        "runtime": "r1 r2 TAP arm64;r2 r1 TAP x64",
        "debugger": "r1;r2;r3",
        "metrics": "r1;r2;r3",
        "tests": "TAP+JUnit;CSV+JSON;XML",
        "package": "arm64;x64;riscv64",
    },
    "F4": {
        "lot": "Foam 6 Cold;Crate 9 Dry",
        "packaging": "Foam;Crate;Wrap",
        "storage": "2:9;-12:-3;15:25",
        "transport": "Cold+Dry;Frozen;Ambient",
    },
    "T1": {
        "train": "Hill Mon;Pine Tue",
        "hotel": "Hill Lake;Oak Dock;Pine Cedar;Pine Reed;Cedar Pine",
        "courier": "Lake;Cedar;Pine;Hill",
        "tour": "Mon Bronze;Tue Bronze;Wed Gold",
        "admission": "Silver;Bronze;Gold",
    },
    "T2": {
        "body": "X2 P1;P1 P2",
        "lens": "X2 W3;W3 H1;P1 H2;H2 H3;P2 Q4",
        "hood": "W3;H2;Q4",
        "battery": "P1 S9;P2 S9;X2 S6",
        "charger": "S9;S6;S7",
    },
    "T3": {
        "image": "R4 v2;R8 v2",
        "compiler": "R4 ObjA;R7 ObjB;R6 ObjC;R8 ObjD",
        "linker": "ObjA v1;ObjB v4;ObjC v5;ObjD v3",
        "reader": "v1;v2;v3",
        "monitor": "v1;v2;v3",
    },
    "T4": {
        "factory": "Central",
        "warehouse": "Central Morning Lake;Central Noon Port",
        "pickup": "Morning;Noon;Night",
        "carrier": "Lake L1;South L3;West L4;Port L2;Central L1",
        "label": "L1;L2;L5",
    },
    "D1": {
        "flight": "Marsh T1;Stone T1",
        "hotel": "Marsh Elm;Vale Bay;Stone Oak;Ridge Ash",
        "car": "T1 Pine;T2 Ash;T3 Elm",
        "voucher": "Elm Pine;Pine Elm;Oak Pine;Pine Oak;Ash Bay;Elm Ash;Oak " "Elm",
    },
    "D2": {
        "bundle": "P3 Dual;P5 Dual",
        "cpu": "P3 A8;P4 A4;P5 A6;P6 A9",
        "gpu": "Dual B6;Slim A6;Wide B4",
        "psu": "A8 B6;B6 A8;A6 B6;B6 A6;A4 B4;A9 B4;A8 B4;A6 A6",
    },
    "D3": {
        "app": "Atlas Lime;Beryl Sky",
        "runtime": "Atlas v1;Coral v3;Beryl v4;Beryl v6",
        "database": "Lime v2;Sky v5;Stone v7",
        "connector": "v1 v2 XML;v2 v1 XML;v3 v5 JSON;v4 v5 XML;v5 v4 XML;v6 v5 "
        "TOML;v1 v7 XML;v4 v2 XML;v3 v2 JSON",
        "settings": "INI;XML;JSON",
    },
    "D4": {
        "lot": "Steel Cargo;Wood Cargo",
        "package": "Steel A;Paper B;Glass C;Wood D",
        "vehicle": "Cargo B;Heavy C;Light D",
        "rig": "A B;B A;C D;D B;B D;C A;A C;D D",
    },
    "M1": {
        "flight": "Bay Desk2;Lake Desk2",
        "hotel": "Bay Blue AM;Hill Jade PM;Lake Gold PM;Oak Red PM",
        "car": "Desk2 Red;Desk4 Gold;Desk1 Green",
        "permit": "Blue Red;Gold Red;Red Gold;Jade Gold;Red Blue;Blue "
        "Green;Gold Green",
        "breakfast": "AM;PM;Full",
    },
    "M2": {
        "board": "P8 S3;P9 S5",
        "cpu": "P8 K1 DDR5;P7 K2 DDR4;P9 K3 DDR5;P9 K4 DDR4",
        "gpu": "S3 K5;S5 K6;S7 K2",
        "cooler": "K1 K5 Pin;K5 K1 Pin;K2 K6 Ring;K3 K6 Clip;K6 K3 Clip;K4 K6 "
        "Tab;K1 K2 Pin;K3 K5 Clip;K2 K5 Ring",
        "bracket": "Clip;Pin;Ring",
        "memory": "DDR3;DDR4;DDR5",
    },
    "M3": {
        "runtime": "v2 DBG;v3 DBG",
        "database": "v8",
        "adapter": "v2 v8 TOML;v9 v8 XML;v3 v8 YAML;v5 v8 CSV;v8 v2 TOML;v8 v3 "
        "YAML;v2 v9 TOML;v3 v5 JSON",
        "config": "TOML;YAML;JSON",
        "profiler": "DBG;Profiler2;Trace3",
    },
    "M4": {
        "lot": "Low Van Glass;Deep Van Glass",
        "carton": "Low North;Tall East;Deep West;Deep South",
        "truck": "Van B3;Rig B4;Mini B2",
        "team": "Glass Dawn;Cold Noon;Live Dusk",
        "slot": "North B3 Dawn East;East B3 Dawn Hill;West B3 Dawn East;South "
        "B3 Dawn Port;South B3 Dusk North;West B4 Dawn South;North B4 "
        "Dawn East;North B3 Noon East;West B3 Dusk East",
        "pass": "East;West;South;North",
    },
}
