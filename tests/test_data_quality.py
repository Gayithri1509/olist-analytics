from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "data" / "processed" / "orders_analysis.csv"

pytestmark = pytest.mark.skipif(not FILE.exists(), reason="run src/export_analysis_dataset.py first")


@pytest.fixture(scope="module")
def df():
    return pd.read_csv(FILE, parse_dates=["purchase_ts", "delivered_ts", "estimated_ts"])


def test_order_id_unique(df):
    assert df["order_id"].is_unique


def test_row_count(df):
    assert len(df) == 99441


def test_unique_customers(df):
    assert df["customer_unique_id"].nunique() == 96096


def test_lost_orders_definition_a(df):
    assert df["order_status"].isin(["canceled", "unavailable"]).sum() == 1234


def test_undelivered_orders_definition_b(df):
    assert df["delivered_ts"].isna().sum() == 2965


def test_date_range(df):
    assert str(df["purchase_ts"].min().date()) == "2016-09-04"
    assert str(df["purchase_ts"].max().date()) == "2018-10-17"


def test_gross_payments(df):
    assert abs(df["payment_value"].sum() - 16008872) <= 2


def test_net_payments(df):
    lost = df["order_status"].isin(["canceled", "unavailable"])
    assert abs(df.loc[~lost, "payment_value"].sum() - 15739137) <= 2


def test_review_scores_valid(df):
    assert df["review_score"].dropna().isin([1, 2, 3, 4, 5]).all()


def test_is_late_matches_delay(df):
    d = df[df["is_late"].notna()]
    assert ((d["delay_days"] > 0).astype(int) == d["is_late"].astype(int)).all()


def test_is_late_missing_only_when_undelivered(df):
    assert (df["is_late"].isna() == df["delivered_ts"].isna()).all()


def test_no_negative_stage_durations(df):
    assert (df["approval_to_carrier_days"].dropna() >= 0).all()
    assert (df["carrier_to_customer_days"].dropna() >= 0).all()


def test_no_negative_money(df):
    assert (df[["items_value", "freight_value", "payment_value"]].fillna(0) >= 0).all().all()