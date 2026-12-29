# World Event Simulator
Run in an empty working directory containing these four scripts. Use Python 3 with requests and lxml.

```sh
mkdir -p wes
curl -fLs https://carnegieendowment.org/features/global-protest-tracker -o prot
python get.py
python extract.py
python ratings.py
python model.py
```

Check for failed downloads before scoring. The original run used 190 complete months of English Wikipedia Current Events (CC BY-SA, see page histories for contributors) and 30 CountryEconomy rating pages. Sources can change. The committed [aggregate data](../evidence.json) records the months used. No full articles are stored here.

The annual rolling evaluation uses earlier years only. The 2027 estimates stop at 2025. Russian months from April 2022 are excluded from both exposure and scoring for ratings. Manual corrections are listed in ratings.py and model.py. Coverage is incomplete. News co-mentions and protest peak sizes use different criteria from settlement. Only rating estimates feed the corresponding 28 country priors in wes.cjs. Model selection used retrospective comparisons. The historical baseline for ratings is the initial 1.2% rate without daily signals.
