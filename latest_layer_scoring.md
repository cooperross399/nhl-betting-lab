# Layer scoring on settled live picks

Settled forward-ledger wagers frozen from 2026-10-22, one bet per wager at the best frozen price, flat 1u, intervals clustered on the game. Each layer is taken out alone and the same wagers repriced against the same prices and outcomes. **Contribution** is units with the layer minus units without it, over the wagers either version bets.

| Layer | Pop. B with | Pop. B without | Contribution (B) | Staked with | Staked without | Contribution (staked) | Verdict |
|:--|:--|:--|--:|:--|:--|--:|:--|
| Each team's own home ice (#344) | +4.2u / 523, +0.8% [-24.1%, +25.7%] | +10.4u / 521, +2.0% [-25.3%, +29.3%] | -6.2u (76 changed; halves +0.5 / -6.6) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -8.7u / 51, -17.1% [-74.4%, +40.2%] | +0.8u | **keep** |
| Last-five team form, team markets (#345) | +4.2u / 523, +0.8% [-24.1%, +25.7%] | +39.8u / 446, +8.9% [-19.6%, +37.5%] | -35.5u (385 changed; halves +10.6 / -46.1) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | +1.8u / 15, +12.1% [-94.9%, +119.1%] | -9.7u | **keep** |
| Rest and travel (#346) | +4.2u / 523, +0.8% [-24.1%, +25.7%] | +8.6u / 529, +1.6% [-22.9%, +26.1%] | -4.4u (44 changed; halves -1.1 / -3.3) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -6.1u / 51, -12.0% [-71.8%, +47.8%] | -1.8u | **keep** |
| Posted lineup: player ratings, aging, skater defence (#346, #353, #354, #356) | +4.2u / 523, +0.8% [-24.1%, +25.7%] | +24.8u / 501, +4.9% [-21.0%, +30.9%] | -20.6u (88 changed; halves -19.0 / -1.5) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | +0.5u / 57, +0.9% [-57.2%, +59.1%] | -8.4u | **cut** |
| Tonight's starting goalies, team markets (#351) | +4.2u / 523, +0.8% [-24.1%, +25.7%] | +52.6u / 526, +10.0% [-16.0%, +36.0%] | -48.4u (271 changed; halves +2.9 / -51.3) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -1.4u / 33, -4.4% [-84.1%, +75.3%] | -6.4u | **keep** |
| Referee crews (#346, #348) | +4.2u / 523, +0.8% [-24.1%, +25.7%] | +4.2u / 523, +0.8% [-24.1%, +25.7%] | +0.0u (0 changed; halves +0.0 / +0.0) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -7.9u / 50, -15.8% [-73.9%, +42.4%] | +0.0u | **keep (too few changed wagers to judge)** |
| PostHockey pre-game blend, 50/50 (#350) | +4.2u / 523, +0.8% [-24.1%, +25.7%] | -0.9u / 585, -0.1% [-22.7%, +22.4%] | +5.1u (96 changed; halves -1.6 / +6.7) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -9.7u / 63, -15.4% [-63.3%, +32.4%] | +1.8u | **keep** |
| Last-five team form, props (#345) | -77.6u / 4,598, -1.7% [-7.4%, +4.0%] | +29.3u / 4,568, +0.6% [-6.1%, +7.4%] | -106.8u (2492 changed; halves -90.9 / -15.9) | +26.3u / 250, +10.5% [-2.9%, +23.9%] | +2.4u / 207, +1.2% [-13.4%, +15.8%] | +23.9u | **keep** |
| Matchup by position, props (#346) | -77.6u / 4,598, -1.7% [-7.4%, +4.0%] | -84.2u / 4,609, -1.8% [-7.5%, +3.8%] | +6.6u (617 changed; halves -19.6 / +26.2) | +26.3u / 250, +10.5% [-2.9%, +23.9%] | +25.9u / 238, +10.9% [-3.6%, +25.4%] | +0.4u | **keep** |
| Self-learning, by side (#383, #427) | -10.3u / 2,810, -0.4% [-10.1%, +9.4%] | -1.8u / 7,137, -0.0% [-5.9%, +5.8%] | -8.5u (5135 changed; halves +27.3 / -35.8) | -19.0u / 187, -10.1% [-36.9%, +16.6%] | -8.0u / 541, -1.5% [-14.7%, +11.7%] | -11.0u | **keep** |

## Notes

```
{
  "generated_at": "2026-11-30T08:54:39+00:00",
  "last_night": "2026-11-28",
  "props": {
    "corr_to_frozen": 0.9966873167330506,
    "full": 119357,
    "matched_wagers": 119357,
    "mean_abs_gap_to_frozen": 0.01622108804854146,
    "position_matchup": 119357,
    "team_form_props": 119357
  },
  "settled_wagers": 152362,
  "team": {
    "boards": 39,
    "games_matched": 240,
    "games_mismatched": 2,
    "games_with_factors": 242
  },
  "window_from": "2026-10-22"
}
```

Every interval spans zero unless it says otherwise: **no demonstrated edge** either way. The rule (fixed before the run) cuts a layer only when taking it out improves both populations, population B by 2+ points over the wagers either version bets, in both halves of the window.
