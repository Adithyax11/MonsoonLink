CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.mandi_prices (
    arrival_date   date,
    state          text,
    district       text,
    market         text,
    commodity      text,
    commodity_code text,
    variety        text,
    grade          text,
    min_price      text,
    max_price      text,
    modal_price    text
);