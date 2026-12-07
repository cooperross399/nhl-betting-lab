# Layer scoring on settled live picks

Settled forward-ledger wagers frozen from 2026-10-22, one bet per wager at the best frozen price, flat 1u, intervals clustered on the game. Each layer is taken out alone and the same wagers repriced against the same prices and outcomes. **Contribution** is units with the layer minus units without it, over the wagers either version bets.

| Layer | Pop. B with | Pop. B without | Contribution (B) | Staked with | Staked without | Contribution (staked) | Verdict |
|:--|:--|:--|--:|:--|:--|--:|:--|
| Each team's own home ice (#344) | +0.3u / 608, +0.0% [-22.3%, +22.3%] | -4.1u / 603, -0.7% [-24.9%, +23.6%] | +4.3u (91 changed; halves +0.5 / +3.8) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -8.7u / 51, -17.1% [-74.4%, +40.2%] | +0.8u | **keep** |
| Last-five team form, team markets (#345) | +0.3u / 608, +0.0% [-22.3%, +22.3%] | +29.9u / 578, +5.2% [-19.0%, +29.3%] | -29.6u (494 changed; halves +10.6 / -40.2) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -3.0u / 22, -13.5% [-91.2%, +64.2%] | -4.9u | **keep** |
| Rest and travel (#346) | +0.3u / 608, +0.0% [-22.3%, +22.3%] | +9.0u / 615, +1.5% [-20.5%, +23.4%] | -8.7u (55 changed; halves -1.1 / -7.6) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -6.1u / 51, -12.0% [-71.8%, +47.8%] | -1.8u | **keep** |
| Posted lineup: player ratings, aging, skater defence (#346, #353, #354, #356) | +0.3u / 608, +0.0% [-22.3%, +22.3%] | +20.8u / 586, +3.6% [-19.5%, +26.6%] | -20.6u (88 changed; halves -19.0 / -1.5) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | +0.5u / 57, +0.9% [-57.2%, +59.1%] | -8.4u | **cut** |
| Tonight's starting goalies, team markets (#351) | +0.3u / 608, +0.0% [-22.3%, +22.3%] | +30.5u / 579, +5.3% [-18.6%, +29.2%] | -30.3u (329 changed; halves +2.9 / -33.2) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -1.4u / 33, -4.4% [-84.1%, +75.3%] | -6.4u | **keep** |
| Referee crews (#346, #348) | +0.3u / 608, +0.0% [-22.3%, +22.3%] | +0.3u / 608, +0.0% [-22.3%, +22.3%] | +0.0u (0 changed; halves +0.0 / +0.0) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -7.9u / 50, -15.8% [-73.9%, +42.4%] | +0.0u | **keep (too few changed wagers to judge)** |
| PostHockey pre-game blend, 50/50 (#350) | +0.3u / 608, +0.0% [-22.3%, +22.3%] | -18.8u / 684, -2.8% [-22.8%, +17.3%] | +19.1u (122 changed; halves -1.6 / +20.7) | -7.9u / 50, -15.8% [-73.9%, +42.4%] | -8.3u / 67, -12.5% [-58.6%, +33.7%] | +0.5u | **keep** |
| Last-five team form, props (#345) | -99.5u / 5,399, -1.8% [-6.9%, +3.2%] | -8.7u / 5,353, -0.2% [-6.2%, +5.8%] | -90.8u (2954 changed; halves -90.9 / +0.2) | +32.0u / 294, +10.9% [-1.5%, +23.2%] | +9.6u / 246, +3.9% [-9.5%, +17.4%] | +22.4u | **keep** |
| Matchup by position, props (#346) | -99.5u / 5,399, -1.8% [-6.9%, +3.2%] | -102.8u / 5,394, -1.9% [-7.0%, +3.1%] | +3.3u (703 changed; halves -19.6 / +22.8) | +32.0u / 294, +10.9% [-1.5%, +23.2%] | +28.7u / 285, +10.1% [-3.1%, +23.2%] | +3.3u | **keep** |
| Self-learning, by side (#383, #427) | +5.1u / 3,006, +0.2% [-9.1%, +9.5%] | -9.9u / 8,382, -0.1% [-5.4%, +5.2%] | +15.0u (6268 changed; halves +27.3 / -12.3) | -13.0u / 194, -6.7% [-33.0%, +19.5%] | +1.3u / 605, +0.2% [-12.1%, +12.5%] | -14.4u | **keep** |

## Notes

```
{
  "generated_at": "2026-12-07T08:49:49+00:00",
  "last_night": "2026-12-05",
  "props": {
    "corr_to_frozen": 0.9966332301304961,
    "full": 138947,
    "matched_wagers": 138947,
    "mean_abs_gap_to_frozen": 0.016246537901094964,
    "position_matchup": 138947,
    "team_form_props": 138947
  },
  "settled_wagers": 177352,
  "team": {
    "boards": 46,
    "games_matched": 288,
    "games_mismatched": 6,
    "games_with_factors": 294
  },
  "window_from": "2026-10-22"
}
```

Every interval spans zero unless it says otherwise: **no demonstrated edge** either way. The rule (fixed before the run) cuts a layer only when taking it out improves both populations, population B by 2+ points over the wagers either version bets, in both halves of the window.
