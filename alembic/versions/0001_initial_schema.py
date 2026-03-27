"""Initial schema for MIM sale bot."""

from alembic import op
import sqlalchemy as sa


revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "ingest_runs",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("source_last_modified", sa.String(length=128), nullable=True),
        sa.Column("status", sa.Enum("started", "success", "failed", name="ingeststatus"), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("processed_rows", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("changed_rows", sa.Integer(), nullable=False, server_default="0"),
    )

    op.create_table(
        "commodity_state",
        sa.Column("nncommodif", sa.BigInteger(), primary_key=True),
        sa.Column("smnfcode", sa.String(length=128), nullable=True),
        sa.Column("modifname", sa.String(length=512), nullable=False),
        sa.Column("total_rest", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("price_value", sa.Numeric(12, 2), nullable=False),
        sa.Column("price_field", sa.String(length=64), nullable=False),
        sa.Column("is_sellout", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("is_old_per_name", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("territory_id", sa.Integer(), nullable=True),
        sa.Column("stock_type", sa.String(length=32), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_commodity_state_smnfcode", "commodity_state", ["smnfcode"])

    op.create_table(
        "notify_events",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("event_type", sa.Enum("new_match", "price_drop", "flags_changed", name="eventtype"), nullable=False),
        sa.Column("nncommodif", sa.BigInteger(), nullable=False),
        sa.Column("old_price", sa.Numeric(12, 2), nullable=True),
        sa.Column("new_price", sa.Numeric(12, 2), nullable=True),
        sa.Column("old_flags", sa.String(length=64), nullable=True),
        sa.Column("new_flags", sa.String(length=64), nullable=True),
        sa.Column("payload", sa.Text(), nullable=True),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_notify_events_nncommodif", "notify_events", ["nncommodif"])

    op.create_table(
        "order_intents",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("token", sa.String(length=64), nullable=False),
        sa.Column("nncommodif", sa.BigInteger(), nullable=False),
        sa.Column("territory_id", sa.Integer(), nullable=False),
        sa.Column("stock_type", sa.String(length=32), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("consumed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_order_intents_token", "order_intents", ["token"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_order_intents_token", table_name="order_intents")
    op.drop_table("order_intents")
    op.drop_index("ix_notify_events_nncommodif", table_name="notify_events")
    op.drop_table("notify_events")
    op.drop_index("ix_commodity_state_smnfcode", table_name="commodity_state")
    op.drop_table("commodity_state")
    op.drop_table("ingest_runs")
    op.execute("DROP TYPE IF EXISTS eventtype")
    op.execute("DROP TYPE IF EXISTS ingeststatus")
