"""Create the initial MeroKrishi relational schema."""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("full_name", sa.String(length=120), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=20), server_default="farmer", nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("role IN ('farmer', 'admin')", name="ck_users_role"),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )
    op.create_table(
        "model_versions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("model_type", sa.String(length=20), nullable=False),
        sa.Column("version", sa.String(length=80), nullable=False),
        sa.Column("artifact_path", sa.String(length=500), nullable=False),
        sa.Column("dataset_hash", sa.String(length=64)),
        sa.Column("metrics", sa.JSON()),
        sa.Column("status", sa.String(length=20), server_default="candidate", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("model_type IN ('crop', 'price')", name="ck_model_versions_type"),
        sa.CheckConstraint("status IN ('candidate', 'active', 'retired', 'rejected')", name="ck_model_versions_status"),
        sa.UniqueConstraint("model_type", "version", name="uq_model_versions_type_version"),
    )
    op.create_index("ix_model_versions_model_type", "model_versions", ["model_type"])

    op.create_table(
        "crop_recommendations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("nitrogen", sa.Float(), nullable=False),
        sa.Column("phosphorus", sa.Float(), nullable=False),
        sa.Column("potassium", sa.Float(), nullable=False),
        sa.Column("temperature", sa.Float(), nullable=False),
        sa.Column("humidity", sa.Float(), nullable=False),
        sa.Column("ph", sa.Float(), nullable=False),
        sa.Column("rainfall", sa.Float(), nullable=False),
        sa.Column("recommendations", sa.JSON(), nullable=False),
        sa.Column("model_version_id", sa.Integer(), sa.ForeignKey("model_versions.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_crop_recommendations_user_created", "crop_recommendations", ["user_id", "created_at"])

    op.create_table(
        "price_records",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("commodity", sa.String(length=120), nullable=False),
        sa.Column("grade", sa.String(length=80), server_default="", nullable=False),
        sa.Column("market", sa.String(length=120), server_default="Kalimati", nullable=False),
        sa.Column("observed_on", sa.Date(), nullable=False),
        sa.Column("unit", sa.String(length=30), server_default="NPR/kg", nullable=False),
        sa.Column("minimum_price", sa.Numeric(12, 4), nullable=False),
        sa.Column("maximum_price", sa.Numeric(12, 4), nullable=False),
        sa.Column("average_price", sa.Numeric(12, 4), nullable=False),
        sa.Column("source_name", sa.String(length=160), nullable=False),
        sa.Column("source_url", sa.Text()),
        sa.Column("source_record_id", sa.String(length=255)),
        sa.Column("imported_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("minimum_price >= 0", name="ck_price_records_minimum_nonnegative"),
        sa.CheckConstraint("maximum_price >= minimum_price", name="ck_price_records_range"),
        sa.CheckConstraint("average_price >= 0", name="ck_price_records_average_nonnegative"),
        sa.CheckConstraint("average_price BETWEEN minimum_price AND maximum_price", name="ck_price_records_average_within_range"),
        sa.UniqueConstraint("commodity", "grade", "market", "observed_on", name="uq_price_records_observation"),
    )
    op.create_index("ix_price_records_commodity_date", "price_records", ["commodity", "observed_on"])

    op.create_table(
        "forecast_runs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("commodity", sa.String(length=120), nullable=False),
        sa.Column("market", sa.String(length=120), server_default="Kalimati", nullable=False),
        sa.Column("model_version_id", sa.Integer(), sa.ForeignKey("model_versions.id", ondelete="SET NULL")),
        sa.Column("data_through_date", sa.Date()),
        sa.Column("horizon_days", sa.Integer(), server_default="7", nullable=False),
        sa.Column("forecast_generated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("horizon_days BETWEEN 1 AND 7", name="ck_forecast_runs_horizon"),
    )
    op.create_index("ix_forecast_runs_commodity", "forecast_runs", ["commodity"])

    op.create_table(
        "forecast_points",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("forecast_run_id", sa.Integer(), sa.ForeignKey("forecast_runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("forecast_date", sa.Date(), nullable=False),
        sa.Column("predicted_price", sa.Numeric(12, 4), nullable=False),
        sa.Column("lower_bound", sa.Numeric(12, 4)),
        sa.Column("upper_bound", sa.Numeric(12, 4)),
        sa.CheckConstraint("predicted_price >= 0", name="ck_forecast_points_nonnegative"),
        sa.UniqueConstraint("forecast_run_id", "forecast_date", name="uq_forecast_points_date"),
    )
    op.create_index("ix_forecast_points_forecast_run_id", "forecast_points", ["forecast_run_id"])

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("action", sa.String(length=120), nullable=False),
        sa.Column("resource_type", sa.String(length=120), nullable=False),
        sa.Column("resource_id", sa.String(length=120)),
        sa.Column("details", sa.JSON()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_audit_logs_created_at", "audit_logs", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_audit_logs_created_at", table_name="audit_logs")
    op.drop_table("audit_logs")
    op.drop_index("ix_forecast_points_forecast_run_id", table_name="forecast_points")
    op.drop_table("forecast_points")
    op.drop_index("ix_forecast_runs_commodity", table_name="forecast_runs")
    op.drop_table("forecast_runs")
    op.drop_index("ix_price_records_commodity_date", table_name="price_records")
    op.drop_table("price_records")
    op.drop_index("ix_crop_recommendations_user_created", table_name="crop_recommendations")
    op.drop_table("crop_recommendations")
    op.drop_index("ix_model_versions_model_type", table_name="model_versions")
    op.drop_table("model_versions")
    op.drop_table("users")
