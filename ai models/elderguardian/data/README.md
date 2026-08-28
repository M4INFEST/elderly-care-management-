The full 1,000,000-row training dataset was deleted after training to keep this
package small (it's fully regeneratable in ~5 seconds).

To regenerate it:
    python3 src/generate_dataset.py --rows 1000000 --out data/vitals_news2_dataset.csv

Then retrain:
    python3 src/train_model.py
