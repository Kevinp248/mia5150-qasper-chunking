"""Recompute the saved paired whole-paper intervals without models or API access."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'output_protocol_rerun_test'
OUT = ROOT / 'reproduced'


def main():
    OUT.mkdir(exist_ok=True)
    rows = pd.DataFrame(json.loads(line) for line in (DATA / 'results.jsonl').read_text(encoding='utf-8').splitlines())
    for split in ('dev', 'test'):
        res = rows.query('split == @split')
        rng = np.random.default_rng(5150)
        estimates = []
        for baseline in ('fixed', 'semantic'):
            for metric, scale in [('f1', 100), ('coverage', 1), ('recovered', 1)]:
                wide = res.pivot(index=['pid', 'qid'], columns='condition', values=metric)
                assert wide[['fixed', 'semantic', 'agentic']].notna().all().all()
                diff = scale * (wide['agentic'].astype(float) - wide[baseline].astype(float))
                per_paper = diff.groupby(level='pid').agg(['sum', 'size']).to_numpy()
                draws = per_paper[rng.integers(0, len(per_paper), size=(10000, len(per_paper)))].sum(axis=1)
                low, high = np.percentile(draws[:, 0] / draws[:, 1], [2.5, 97.5])
                estimates.append(dict(comparison=f'agentic − {baseline}', metric=metric, diff=diff.mean(), ci_low=low, ci_high=high))
        computed = pd.DataFrame(estimates)
        saved = pd.read_csv(DATA / f'bootstrap_{split}.csv')
        assert computed[['comparison', 'metric']].equals(saved[['comparison', 'metric']])
        np.testing.assert_allclose(computed[['diff', 'ci_low', 'ci_high']], saved[['diff', 'ci_low', 'ci_high']], rtol=0, atol=1e-10)
        computed.to_csv(OUT / f'bootstrap_{split}.csv', index=False)
        print(f'{split}: all six paired intervals reproduced; pairwise, no multiplicity adjustment.')


if __name__ == '__main__':
    main()
