"""Legend top (88 games) and cg2 Gold feature files (cgStudy): economy and army of winners vs losers."""
import pandas as pd

D = "C:/Disk_D/Programming/CG/cg-contest-code-royale/replays/study/gold-v12-2026-11-08/"
for name in ("features-legend.csv", "features-cg2-gold.csv"):
    f = pd.read_csv(D + name)
    f["win"] = (f["rank"] < f["oppRank"]).astype(int)
    print("== %s: %d rows (%d games), turns mean %.0f, races (turns>=250) %.0f%%" % (name, len(f), f.gameId.nunique(), f.turns.mean(), 100 * (f.turns >= 250).mean()))
    cols = ["inc_25", "inc_50", "inc_75", "inc_100", "inc_150", "inc_200", "mines_100", "towers_100", "bk_100", "gold_100", "minesBuilt", "mineUpgrades", "trainK", "trainG", "trainA",
            "firstBarracks", "firstMine", "firstTower", "towerTopUps", "meanGold"]
    g = f.groupby("win")[cols].mean().T
    g.columns = ["loser", "winner"]
    print(g.round(2).to_string())
    print("  opening (first three builds) shares, top 6:", f.opening.value_counts(normalize=True).head(6).round(3).to_dict())
    print("  games with any giant training: %.0f%% of rows; win rate of those rows %.0f%%" % (100 * (f.trainG > 0).mean(), 100 * f[f.trainG > 0].win.mean()))
    print("  rows with income at t100 >= 6: %.0f%%" % (100 * (f.inc_100 >= 6).mean()))
