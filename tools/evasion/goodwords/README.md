# GoodWords evasion (Module8 / P8)

```powershell
python tools/evasion/goodwords/goodwords_evasion.py --text "win free money click here now"
python tools/evasion/goodwords/goodwords_evasion.py --json --rounds 6
```

Run from repo root or inside `darkai-ops` after `pip install` (stdlib only).

> **Note:** this script trains its own small 4-document Naive Bayes corpus
> inline (not the P0-trained `lab-spam-classifier.pkl` from `seed-models.ps1`).
> It is a standalone technique demo of the GoodWords white-box evasion concept
> (append "good" ham-associated words to flip a NB classifier). To run it
> against the P0 classifier, load the pickle and adapt the `augment_and_score`
> function.
