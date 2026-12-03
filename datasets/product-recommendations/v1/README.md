# product-recommendations (v1.0.0)

Sample CSV interaction dataset for collaborative filtering and recommendation system benchmarks.

## Columns

- `user_id`: Unique user identifier
- `item_id`: Unique product/item identifier
- `rating`: Interaction rating (`0.0` to `5.0`)
- `timestamp`: ISO-8601 UTC timestamp of the interaction
- `category`: Product category
- `event_type`: Interaction type (`view`, `click`, `add_to_cart`, `purchase`, `rating`)

## Splits

- `train.csv`: 10 records
- `validation.csv`: 3 records
- `test.csv`: 3 records
