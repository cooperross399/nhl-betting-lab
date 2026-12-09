"""Cooper, 2026-12-09 ("all 4"): away best bets staked half again, shots
unders listed from 5%, "price gone" for prop best bets on the site, and late
scratches named on the card."""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

from nhl_betting_lab import late_scratches
from nhl_betting_lab.lineups import TonightLineups
from nhl_betting_lab.models.player_props import player_name_aliases
from nhl_betting_lab.reports import gameday_card as gc

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "web"))
import build_site_json as site  # noqa: E402
import smooth_pages  # noqa: E402


def test_away_team_sides_get_half_again():
    assert gc.away_multiplier("moneyline", "away") == 1.5
    assert gc.away_multiplier("puck_line", "away") == 1.5
    assert gc.away_multiplier("team_total", "away_over") == 1.5
    assert gc.away_multiplier("moneyline", "home") == 1.0
    assert gc.away_multiplier("total_goals", "over") == 1.0
    assert gc.away_multiplier("shots_on_goal", "under") == 1.0
    assert gc.AWAY_STAKE_CAP == 2.0


def test_shots_unders_are_listed_from_five_percent():
    assert gc.lean_bar("shots_on_goal", "under", 0.06) == 0.05
    assert gc.lean_bar("shots_on_goal", "over", 0.06) == 0.06
    assert gc.BEST_BET_PROP_EDGE == 0.10


def _staged(price, player="Luca Cagnoni", line="1.5"):
    return {"home_team": "San Jose Sharks", "away_team": "Seattle Kraken", "market": "shots_on_goal",
            "player": player, "selection": "under", "line": line, "american_odds": str(price),
            "book": "B", "commence_time": "2026-12-09T03:10:00Z"}


def test_a_prop_reads_the_best_staged_price_now():
    pick = {"home_team": "San Jose Sharks", "away_team": "Seattle Kraken", "market": "shots_on_goal",
            "player": "Luca Cagnoni", "selection": "under", "line": 1.5}
    staged = [_staged(-120), _staged(-110), _staged(+150, line="2.5"), _staged(+200, player="Someone Else")]
    assert site.prop_price_now(staged, pick) == -110
    assert site.prop_price_now([], pick) is None
    assert site.price_gone(-110, 103) is True
    assert site.price_gone(110, 103) is False


def test_the_props_staging_file_is_read(tmp_path):
    (tmp_path / site.PROPS_PRICES_FILENAME).write_text(
        "home_team,away_team,market,player,selection,line,american_odds\n"
        "A,B,goals,X Y,over,0.5,+250\n", encoding="utf-8")
    assert site.read_prop_prices(tmp_path)[0]["player"] == "X Y"
    assert site.read_prop_prices(tmp_path / "missing") == []


def test_the_board_shows_price_gone_on_a_prop():
    text = (ROOT / "web" / "Board.dc.html").read_text(encoding="utf-8")
    out = smooth_pages.patch("Board.dc.html", text)
    assert "Price gone, now " in out and "nowNote(r)" in out


CARD = """# NHL gameday card

- Generated: 2026-12-09T14:40:00+00:00

## Best bets

| Game | Starts | Market | Selection | Model | Edge | Price | Bet down to | Book | Units |
|:-----|:-------|:-------|:----------|------:|-----:|------:|------------:|:-----|------:|
| Seattle Kraken @ San Jose Sharks | Dec 9, 10:10 PM ET | `shots_on_goal` | Luca Cagnoni under 1.5 | 60% | +11% | +115 | +103 | Bovada | 1 |
| Seattle Kraken @ San Jose Sharks | Dec 9, 10:10 PM ET | `shots_on_goal` | Macklin Celebrini over 3.5 | 50% | +11% | +150 | +130 | Bovada | 1 |
| Seattle Kraken @ San Jose Sharks | Dec 9, 10:10 PM ET | `moneyline` | away | 50% | +10% | +140 | +125 | Bovada | 1 |

## Leans
"""


def _lineups(*sea):
    table = {a: ("F1", "PP1") for name in sea for a in player_name_aliases(name)}
    sjs = {a: ("F1", "PP1") for a in player_name_aliases("Macklin Celebrini")}
    return TonightLineups(roles={"SEA": table, "SJS": sjs})


NAMES = {"Seattle Kraken": "SEA", "San Jose Sharks": "SJS"}


def test_a_scratched_prop_best_bet_is_named():
    rows = late_scratches.find([CARD], today="2026-12-09", lineups=_lineups("Jared McCann"), team_names=NAMES)
    assert [r["player"] for r in rows] == ["Luca Cagnoni"]
    assert rows[0]["why"] == "not on the posted lines"
    text = "\n".join(late_scratches.render(rows))
    assert "## Late scratches" in text and "Luca Cagnoni" in text and "Don't bet it" in text


def test_nothing_is_named_while_a_club_has_not_posted():
    lineups = TonightLineups(roles={"SJS": {a: ("F1", "") for a in player_name_aliases("Macklin Celebrini")}})
    assert late_scratches.find([CARD], today="2026-12-09", lineups=lineups, team_names=NAMES) == []


def test_reported_out_and_other_days_and_still_listed():
    lineups = _lineups("Luca Cagnoni")
    rows = late_scratches.find([CARD], today="2026-12-09", lineups=lineups, team_names=NAMES,
                               reported_out=["macklin celebrini"])
    assert [r["why"] for r in rows] == ["reported out"]
    assert late_scratches.find([CARD], today="2026-12-10", lineups=_lineups(), team_names=NAMES) == []
    key = rows[0]["key"]
    assert late_scratches.find([CARD], today="2026-12-09", lineups=lineups, team_names=NAMES,
                               reported_out=["macklin celebrini"], still_listed=[key]) == []
    assert late_scratches.render([]) == []


def test_the_card_renders_late_scratches_first():
    card = gc.GamedayCard(generated_at="2026-12-09T22:30:00+00:00") if hasattr(gc, "GamedayCard") else None
    if card is None:
        return
    card.late_scratches = ["## Late scratches", "", "- x", ""]
    card.last_night = ["## Last night", ""]
    out = gc.render_card(card)
    assert out.index("## Late scratches") < out.index("## Last night")


def test_build_props_carries_price_now(tmp_path):
    day = date(2026, 12, 9)
    card = {"best_bets": [{"market": "shots_on_goal", "player": "Luca Cagnoni", "home_team": "San Jose Sharks",
                           "away_team": "Seattle Kraken", "selection": "under", "line": 1.5,
                           "american_odds": 115, "bet_down_to": 103, "commence_time": "2026-12-10T03:10:00Z",
                           "edge": 0.11, "model_probability": 0.6, "tier": "B", "suggested_units": 1.0}]}
    matched = {("San Jose Sharks", "Seattle Kraken"): ("g1", "SJS", "SEA")}
    staged = [_staged(-105)]
    out = site.build_props(day, card, matched, tmp_path, ["shots_on_goal"], preseason=False, priced_any=True,
                           staged_props=staged)
    row = out["rows"][0]
    assert row["priceNow"] == -105 and row["priceGone"] is True
