# Layer scoring on settled live picks

Settled forward-ledger wagers frozen from 2026-10-22, one bet per wager at the best frozen price, flat 1u, intervals clustered on the game. Each layer is taken out alone and the same wagers repriced against the same prices and outcomes. **Contribution** is units with the layer minus units without it, over the wagers either version bets.

| Layer | Pop. B with | Pop. B without | Contribution (B) | Staked with | Staked without | Contribution (staked) | Verdict |
|:--|:--|:--|--:|:--|:--|--:|:--|
| Each team's own home ice (#344) | -6.7u / 615, -1.1% [-23.2%, +21.0%] | -11.1u / 610, -1.8% [-25.8%, +22.2%] | +4.3u (93 changed; halves +0.5 / +3.8) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -8.7u / 51, -17.1% [-74.4%, +40.2%] | +0.8u | **keep** |
| Last-five team form, team markets (#345) | -6.7u / 615, -1.1% [-23.2%, +21.0%] | +19.7u / 594, +3.3% [-20.4%, +27.0%] | -26.5u (513 changed; halves +10.6 / -37.1) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -3.0u / 22, -13.5% [-91.2%, +64.2%] | -4.9u | **keep** |
| Rest and travel (#346) | -6.7u / 615, -1.1% [-23.2%, +21.0%] | +1.7u / 624, +0.3% [-21.4%, +21.9%] | -8.4u (57 changed; halves -1.1 / -7.3) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -6.1u / 51, -12.0% [-71.8%, +47.8%] | -1.8u | **keep** |
| Posted lineup: player ratings, aging, skater defence (#346, #353, #354, #356) | -6.7u / 615, -1.1% [-23.2%, +21.0%] | +13.8u / 593, +2.3% [-20.5%, +25.2%] | -20.6u (88 changed; halves -19.0 / -1.5) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | +0.5u / 57, +0.9% [-57.2%, +59.1%] | -8.4u | **cut** |
| Tonight's starting goalies, team markets (#351) | -6.7u / 615, -1.1% [-23.2%, +21.0%] | +28.5u / 581, +4.9% [-18.9%, +28.7%] | -35.3u (336 changed; halves +2.9 / -38.2) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -1.4u / 33, -4.4% [-84.1%, +75.3%] | -6.4u | **keep** |
| Referee crews (#346, #348) | -6.7u / 615, -1.1% [-23.2%, +21.0%] | -6.7u / 615, -1.1% [-23.2%, +21.0%] | +0.0u (0 changed; halves +0.0 / +0.0) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -7.9u / 50, -15.8% [-73.9%, +42.4%] | +0.0u | **keep (too few changed wagers to judge)** |
| PostHockey pre-game blend, 50/50 (#350) | -6.7u / 615, -1.1% [-23.2%, +21.0%] | -26.8u / 692, -3.9% [-23.8%, +16.0%] | +20.1u (123 changed; halves -1.6 / +21.7) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -8.3u / 67, -12.5% [-58.6%, +33.7%] | +0.5u | **keep** |
| Last-five team form, props (#345) | -91.8u / 5,579, -1.6% [-6.6%, +3.3%] | -24.7u / 5,535, -0.4% [-6.3%, +5.4%] | -67.2u (3070 changed; halves -90.9 / +23.8) | +34.7u / 308, +11.3% [-0.9%, +23.4%] | +13.7u / 255, +5.4% [-8.1%, +18.8%] | +21.0u | **keep** |
| Matchup by position, props (#346) | -91.8u / 5,579, -1.6% [-6.6%, +3.3%] | -100.4u / 5,573, -1.8% [-6.7%, +3.1%] | +8.6u (724 changed; halves -19.6 / +28.2) | +34.7u / 308, +11.3% [-0.9%, +23.4%] | +33.6u / 300, +11.2% [-2.0%, +24.5%] | +1.0u | **keep** |
| Self-learning, by side (#383, #427) | +5.5u / 3,040, +0.2% [-9.0%, +9.4%] | -62.6u / 8,642, -0.7% [-5.9%, +4.5%] | +68.1u (6510 changed; halves +27.3 / +40.8) | -13.0u / 194, -6.7% [-33.0%, +19.5%] | +5.4u / 626, +0.9% [-11.3%, +13.0%] | -18.5u | **keep** |

## Notes

```
{
  "generated_at": "2026-12-08T14:22:37+00:00",
  "last_night": "2026-12-07",
  "props": {
    "corr_to_frozen": 0.9966217889674713,
    "full": 142856,
    "matched_wagers": 142856,
    "mean_abs_gap_to_frozen": 0.01626175835105037,
    "position_matchup": 142856,
    "team_form_props": 142856
  },
  "settled_wagers": 182467,
  "team": {
    "boards": 48,
    "games_matched": 298,
    "games_mismatched": 10,
    "games_with_factors": 308
  },
  "window_from": "2026-10-22"
}
```

Every interval spans zero unless it says otherwise: **no demonstrated edge** either way. The rule (fixed before the run) cuts a layer only when taking it out improves both populations, population B by 2+ points over the wagers either version bets, in both halves of the window.
