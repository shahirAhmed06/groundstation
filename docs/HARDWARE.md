# Hardware: what to buy and how to set it up

## Shopping list

| item | pick | ~cost | notes |
|---|---|---|---|
| SDR | **RTL-SDR Blog V4** | $35–40 | rtl-sdr.com store or Amazon. Get the dongle-only or the kit with the multipurpose dipole (see below). |
| Antenna | **137 MHz QFH** | $50–90 | Search eBay/Etsy for "137 MHz QFH antenna" — several makers sell tested ones. Alternative: RTL-SDR Blog's $15 dipole kit set up as a 120° V-dipole works surprisingly well and ships with the V4 kit. |
| LNA (recommended) | **Nooelec SAWbird+ NOAA** | $35 | Filtered amplifier tuned for 137 MHz. The single biggest image-quality upgrade after the antenna itself. Powered via the dongle's bias-T (the V4 can supply it — enable with `rtl_biast`). |
| Coax | RG58/LMR-240, SMA ends | $10–20 | Keep it short (≤10 m); every meter eats signal. |
| Misc | SMA adapters, mast/mount | $10 | QFH wants to sit vertically with open sky. |

**Total: ~$90–170** depending on antenna choice. Minimum viable: V4 kit
with its dipole in V-configuration, ~$55.

## Placement

- **Sky view beats height.** A spot seeing horizon-to-horizon north-south
  matters more than being high up — the satellites travel pole-to-pole.
- Away from the house's noise (LED drivers, ethernet, USB3 are all loud at
  VHF). Even a few meters helps.
- QFH: mount vertically, no tuning needed. V-dipole: horizontal, the two
  arms opened to 120°, apex pointing north, ~1 m+ off the ground.

## Software to install when hardware arrives

```sh
sudo apt install rtl-sdr soapysdr-module-rtlsdr gqrx-sdr gpredict
```

SatDump (the decoder): grab the Ubuntu .deb from
https://www.satdump.org → `sudo apt install ./satdump*.deb`

Then: `python -m station doctor` should go all green, and
`python -m station run` starts the station.

## First-light procedure (assembly day)

1. `rtl_test` — dongle enumerates, no sample drops.
2. gqrx: tune 162.55 MHz — NOAA Weather Radio (a strong terrestrial
   station near Lansing); confirms antenna+dongle hear *something*.
3. `python -m station predict` — pick the next >40° pass.
4. During the pass, watch 137.9 MHz in gqrx: look for the wide (~120 kHz)
   stripe with the Doppler S-curve. Screenshot = first light.
5. `python -m station run` — let it capture the next pass for real, and
   check `data/passes/<timestamp>/` for the decoded images.
