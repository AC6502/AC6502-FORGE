# Parts for a new board

Every through-hole board in the family is built from one kit of common parts, which hobbyists already have. A new
through-hole design takes each part's value and footprint from this table; a part the table doesn't cover is raised
with the change. The reference boards are the ACE Board 1.1 (the computer core and the I/O decode) and the COB's
Backplane Pro 1.1 (the oscillator, the LM555 and 2N3904 reset, the barrel jack and the power switch). Made revisions
keep the parts they were made and tested with.

| Part | Values | Footprint | Part number |
|---|---|---|---|
| Resistor, 1/6 W | 330, 1k, 10k, 47k, 100k, 1M (4.7k in the catalog) | `R_Axial_DIN0204_L3.6mm_D1.6mm_P5.08mm_Horizontal` | Yageo `MFR-12FTF52-*` |
| Ceramic capacitor | 100 nF, 1 µF, 2.2 nF, 1 nF, 22 pF (3.3 nF, 33 pF in the catalog) | `C_Disc_D5.0mm_W2.5mm_P2.50mm` | KYOCERA AVX SR series: SR205C104KAR, SR205E105MAR, SR155C222KAR, SR155C102KAR, SR151A220JAR |
| Electrolytic | 10 µF | `CP_Radial_D4.0mm_P1.50mm` | Panasonic EEA-GA1C100 |
| Small-signal diode | BAT85 (Schottky), 1N914 | `D_DO-35_SOD27_P7.62mm_Horizontal` | Vishay BAT85S-TR, onsemi 1N914 |
| NPN transistor | 2N3904 | `TO-92_Inline` | onsemi 2N3904BU |
| LED | 3 mm, color the builder's choice | `LED_D3.0mm` | Würth 151031VS06000 |
| Logic and other ICs | 74HC00, '02, '30, '138, '163, '573, LM555, MM74C922, MAX232 … | `DIP-n_W7.62mm_Socket_LongPads` / `DIP-n_W15.24mm_Socket_LongPads`, socketed | 3M 4800-series sockets (`socket-dip-*`) |
| BIOS ROM (AT28C256) | | `DIP_Socket-28_W11.9mm_W12.7mm_W15.24mm_W17.78mm_W18.5mm_3M_228-1277-00-0602J`: takes a ZIF or an ordinary socket | the only part in a ZIF socket |
| Other EEPROMs (the KC Monitor's AT28C64) | | `DIP-28_W15.24mm_Socket_LongPads` | |
| CPU oscillator | 1 MHz DIP-14 can, soldered (the ACE: 16 MHz, divided) | `Oscillator_DIP-14` | ECS-100AX-010 (16 MHz: ECS-100AX-160) |
| ACIA crystal | 1.8432 MHz | `Crystal_HC49-U_Vertical` | Abracon AB-1.8432MHZ-B2 |
| Power input | 5 V, center positive | `BarrelJack_Horizontal` | Same Sky PJ-102AH |
| Power switch | | `6502 Parts:Power Switch` | E-Switch 400MSP1R6BLKM6QE |
| Reset button | | `SW_PUSH_6mm_H5mm` | Same Sky TS02-66-50-BK-160-LCR-D (5 mm tall) |
| Off-board header, single-board machine | | `PinHeader_1x02_P2.54mm_Vertical` | cut from a Sullins PRPC040SAAN-RC strip |
| Off-board header, multi-board machine | | `JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical` | JST B2B-XH-A |
| DIP switch (IO ENABLE) | 8-way | `SW_DIP_SPSTx08_Slide_9.78x22.5mm_W7.62mm_P2.54mm` | CTS 206-8 |
| Trimmer | 10k | `6502 Parts:Trimmer 3386F` | Bourns 3386F-1-103LF |
| Test points | VCC, GND; CLK | `TestPoint_Pad_2.5x2.5mm`; `TestPoint_Pad_1.0x1.0mm` | |
| Card slot, 6502 BUS header | | `6502 Parts:6502 Card Slot`, `6502 Parts:6502 Bus Connector` | TE 5-5530843-4; Würth 61204021621 (keyed box header) |
| GPIO port | 2×6 | `6502 Parts:6502 GPIO Connector` | Adam Tech BHR-12-VUA |
| Pin headers, sockets, shunts | | `Connector_PinHeader_2.54mm` / `Connector_PinSocket_2.54mm` | Sullins PRPC040SAAN-RC / PRPC040DAAN-RC strips; shunt Amphenol 63429-202LF |

- **A value names the part as fitted:** "1 MHz", not "OCXO-14"; "W65C21N", not "65C21"; "BAT85", not "D_Schottky".
  The BOM reads the value. A part that isn't fitted says so in its value ("DNP: …").
- **No board has a diode in its power path,** so the table has no power diode: every board runs at the supply's full
  5 V. Power comes in on the barrel jack, never a screw terminal, wired straight to the power switch. The COB's
  Clock Card takes the jack straight to `VCC`, with no switch, and the VCS Main Board, a surface-mount board, keeps
  its USB-C input.
- **A backplane carries no decoupling capacitors.** Each card that plugs in has 100 nF on each of its own chips.
- **The 5.00 mm-pitch disc capacitors** (the SR215 series) are only on made boards, such as the Keypad Helper Rev 1.0.
- **Which off-board header a board takes** follows the kind of build: the rule is under *Off-board headers* in each
  repository's `Hardware/README.md`.
