from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AssessmentQuestions(Base):
    __tablename__ = "assessment_questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    category = Column(String)
    question_text = Column(String)
    response_type = Column(String)
    weight = Column(Float)
    dpdp_rule_reference = Column(String, nullable=True)
    version_tag = Column(String)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AssessmentResponses(Base):
    __tablename__ = "assessment_responses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    question_id = Column(Integer)
    response_value = Column(String, nullable=True)
    evidence_file_url = Column(String, nullable=True)
    comments = Column(String, nullable=True)
    compliance_score = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AssessmentSessions(Base):
    __tablename__ = "assessment_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(Integer)
    initiated_by_user_id = Column(Integer)
    status = Column(String)
    overall_score = Column(Float, nullable=True)
    question_version_tag = Column(String, nullable=True)
    submitted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AuditLogs(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    company_id = Column(Integer, nullable=True)
    action_type = Column(String)
    entity_type = Column(String, nullable=True)
    entity_id = Column(Integer, nullable=True)
    action_detail = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Companies(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_name = Column(String)
    industry_sector = Column(String, nullable=True)
    contact_email = Column(String)
    is_active = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CompanyUsers(Base):
    __tablename__ = "company_users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(Integer)
    user_id = Column(Integer)
    full_name = Column(String)
    role = Column(String)
    is_active = Column(Integer)
    last_login_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DashboardMetrics(Base):
    __tablename__ = "dashboard_metrics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    company_id = Column(Integer)
    metric_date = Column(String)
    overall_compliance_score = Column(Float, nullable=True)
    total_assessments_completed = Column(Integer, nullable=True)
    total_assessments_in_progress = Column(Integer, nullable=True)
    highest_risk_category = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GeneratedReports(Base):
    __tablename__ = "generated_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    company_id = Column(Integer)
    generated_by_user_id = Column(Integer)
    report_format = Column(String)
    file_url = Column(String)
    report_snapshot_score = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RuleFileUploads(Base):
    __tablename__ = "rule_file_uploads"

    id = Column(Integer, primary_key=True, autoincrement=True)
    uploaded_by_user_id = Column(Integer)
    file_type = Column(String)
    file_name = Column(String)
    file_url = Column(String)
    version_tag = Column(String)
    parse_status = Column(String)
    parse_error_message = Column(String, nullable=True)
    question_count = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SectionScores(Base):
    __tablename__ = "section_scores"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    category = Column(String)
    total_questions = Column(Integer)
    answered_questions = Column(Integer)
    section_score = Column(Float)
    compliance_status = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SessionTokens(Base):
    __tablename__ = "session_tokens"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    token_hash = Column(String)
    expires_at_dt = Column(DateTime, server_default=text_sql("now()"))
    is_revoked = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TwoFactorTokens(Base):
    __tablename__ = "two_factor_tokens"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    token_hash = Column(String)
    expires_at_dt = Column(DateTime, server_default=text_sql("now()"))
    is_used = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


