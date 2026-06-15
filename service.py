from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_generated_reports(
    request: Request,
    db: Session,
):

    query = db.query(models.GeneratedReports)

    generated_reports_all = query.all()
    generated_reports_all = (
        [new_data.to_dict() for new_data in generated_reports_all]
        if generated_reports_all
        else generated_reports_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"generated_reports_all": generated_reports_all},
    }
    return res


async def get_rule_file_uploads(
    request: Request,
    db: Session,
):

    query = db.query(models.RuleFileUploads)

    rule_file_uploads_all = query.all()
    rule_file_uploads_all = (
        [new_data.to_dict() for new_data in rule_file_uploads_all]
        if rule_file_uploads_all
        else rule_file_uploads_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rule_file_uploads_all": rule_file_uploads_all},
    }
    return res


async def get_rule_file_uploads_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RuleFileUploads)
    query = query.filter(and_(models.RuleFileUploads.id == id))

    rule_file_uploads_one = query.first()

    rule_file_uploads_one = (
        (
            rule_file_uploads_one.to_dict()
            if hasattr(rule_file_uploads_one, "to_dict")
            else vars(rule_file_uploads_one)
        )
        if rule_file_uploads_one
        else rule_file_uploads_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rule_file_uploads_one": rule_file_uploads_one},
    }
    return res


async def post_rule_file_uploads(
    request: Request,
    db: Session,
    raw_data: schemas.PostRuleFileUploads,
):
    uploaded_by_user_id: Union[int, float] = raw_data.uploaded_by_user_id
    file_type: str = raw_data.file_type
    file_name: str = raw_data.file_name
    file_url: str = raw_data.file_url
    version_tag: str = raw_data.version_tag
    parse_status: str = raw_data.parse_status
    parse_error_message: str = raw_data.parse_error_message
    question_count: Union[int, float] = raw_data.question_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "file_url": file_url,
        "file_name": file_name,
        "file_type": file_type,
        "version_tag": version_tag,
        "parse_status": parse_status,
        "created_at_dt": created_at_dt,
        "question_count": question_count,
        "parse_error_message": parse_error_message,
        "uploaded_by_user_id": uploaded_by_user_id,
    }
    new_rule_file_uploads = models.RuleFileUploads(**record_to_be_added)
    db.add(new_rule_file_uploads)
    db.commit()
    db.refresh(new_rule_file_uploads)
    rule_file_uploads_inserted_record = new_rule_file_uploads.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "rule_file_uploads_inserted_record": rule_file_uploads_inserted_record
        },
    }
    return res


async def put_rule_file_uploads_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRuleFileUploadsId,
):
    id: str = raw_data.id
    uploaded_by_user_id: Union[int, float] = raw_data.uploaded_by_user_id
    file_type: str = raw_data.file_type
    file_name: str = raw_data.file_name
    file_url: str = raw_data.file_url
    version_tag: str = raw_data.version_tag
    parse_status: str = raw_data.parse_status
    parse_error_message: str = raw_data.parse_error_message
    question_count: Union[int, float] = raw_data.question_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RuleFileUploads)
    query = query.filter(and_(models.RuleFileUploads.id == id))
    rule_file_uploads_edited_record = query.first()

    if rule_file_uploads_edited_record:
        for key, value in {
            "id": id,
            "file_url": file_url,
            "file_name": file_name,
            "file_type": file_type,
            "version_tag": version_tag,
            "parse_status": parse_status,
            "created_at_dt": created_at_dt,
            "question_count": question_count,
            "parse_error_message": parse_error_message,
            "uploaded_by_user_id": uploaded_by_user_id,
        }.items():
            setattr(rule_file_uploads_edited_record, key, value)

        db.commit()

        db.refresh(rule_file_uploads_edited_record)

        rule_file_uploads_edited_record = (
            rule_file_uploads_edited_record.to_dict()
            if hasattr(rule_file_uploads_edited_record, "to_dict")
            else vars(rule_file_uploads_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rule_file_uploads_edited_record": rule_file_uploads_edited_record},
    }
    return res


async def delete_rule_file_uploads_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RuleFileUploads)
    query = query.filter(and_(models.RuleFileUploads.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        rule_file_uploads_deleted = record_to_delete.to_dict()
    else:
        rule_file_uploads_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rule_file_uploads_deleted": rule_file_uploads_deleted},
    }
    return res


async def get_generated_reports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GeneratedReports)
    query = query.filter(and_(models.GeneratedReports.id == id))

    generated_reports_one = query.first()

    generated_reports_one = (
        (
            generated_reports_one.to_dict()
            if hasattr(generated_reports_one, "to_dict")
            else vars(generated_reports_one)
        )
        if generated_reports_one
        else generated_reports_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"generated_reports_one": generated_reports_one},
    }
    return res


async def post_generated_reports(
    request: Request,
    db: Session,
    raw_data: schemas.PostGeneratedReports,
):
    session_id: Union[int, float] = raw_data.session_id
    company_id: Union[int, float] = raw_data.company_id
    generated_by_user_id: Union[int, float] = raw_data.generated_by_user_id
    report_format: str = raw_data.report_format
    file_url: str = raw_data.file_url
    report_snapshot_score: float = raw_data.report_snapshot_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "file_url": file_url,
        "company_id": company_id,
        "session_id": session_id,
        "created_at_dt": created_at_dt,
        "report_format": report_format,
        "generated_by_user_id": generated_by_user_id,
        "report_snapshot_score": report_snapshot_score,
    }
    new_generated_reports = models.GeneratedReports(**record_to_be_added)
    db.add(new_generated_reports)
    db.commit()
    db.refresh(new_generated_reports)
    generated_reports_inserted_record = new_generated_reports.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "generated_reports_inserted_record": generated_reports_inserted_record
        },
    }
    return res


async def put_generated_reports_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGeneratedReportsId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    company_id: Union[int, float] = raw_data.company_id
    generated_by_user_id: Union[int, float] = raw_data.generated_by_user_id
    report_format: str = raw_data.report_format
    file_url: str = raw_data.file_url
    report_snapshot_score: float = raw_data.report_snapshot_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GeneratedReports)
    query = query.filter(and_(models.GeneratedReports.id == id))
    generated_reports_edited_record = query.first()

    if generated_reports_edited_record:
        for key, value in {
            "id": id,
            "file_url": file_url,
            "company_id": company_id,
            "session_id": session_id,
            "created_at_dt": created_at_dt,
            "report_format": report_format,
            "generated_by_user_id": generated_by_user_id,
            "report_snapshot_score": report_snapshot_score,
        }.items():
            setattr(generated_reports_edited_record, key, value)

        db.commit()

        db.refresh(generated_reports_edited_record)

        generated_reports_edited_record = (
            generated_reports_edited_record.to_dict()
            if hasattr(generated_reports_edited_record, "to_dict")
            else vars(generated_reports_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"generated_reports_edited_record": generated_reports_edited_record},
    }
    return res


async def get_company_users(
    request: Request,
    db: Session,
):

    query = db.query(models.CompanyUsers)

    company_users_all = query.all()
    company_users_all = (
        [new_data.to_dict() for new_data in company_users_all]
        if company_users_all
        else company_users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_users_all": company_users_all},
    }
    return res


async def get_company_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompanyUsers)
    query = query.filter(and_(models.CompanyUsers.id == id))

    company_users_one = query.first()

    company_users_one = (
        (
            company_users_one.to_dict()
            if hasattr(company_users_one, "to_dict")
            else vars(company_users_one)
        )
        if company_users_one
        else company_users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_users_one": company_users_one},
    }
    return res


async def delete_generated_reports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GeneratedReports)
    query = query.filter(and_(models.GeneratedReports.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        generated_reports_deleted = record_to_delete.to_dict()
    else:
        generated_reports_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"generated_reports_deleted": generated_reports_deleted},
    }
    return res


async def get_assessment_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.AssessmentSessions)

    assessment_sessions_all = query.all()
    assessment_sessions_all = (
        [new_data.to_dict() for new_data in assessment_sessions_all]
        if assessment_sessions_all
        else assessment_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assessment_sessions_all": assessment_sessions_all},
    }
    return res


async def get_assessment_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssessmentSessions)
    query = query.filter(and_(models.AssessmentSessions.id == id))

    assessment_sessions_one = query.first()

    assessment_sessions_one = (
        (
            assessment_sessions_one.to_dict()
            if hasattr(assessment_sessions_one, "to_dict")
            else vars(assessment_sessions_one)
        )
        if assessment_sessions_one
        else assessment_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assessment_sessions_one": assessment_sessions_one},
    }
    return res


async def post_assessment_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostAssessmentSessions,
):
    company_id: Union[int, float] = raw_data.company_id
    initiated_by_user_id: Union[int, float] = raw_data.initiated_by_user_id
    status: str = raw_data.status
    overall_score: float = raw_data.overall_score
    question_version_tag: str = raw_data.question_version_tag
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "company_id": company_id,
        "created_at_dt": created_at_dt,
        "overall_score": overall_score,
        "updated_at_dt": updated_at_dt,
        "submitted_at_dt": submitted_at_dt,
        "initiated_by_user_id": initiated_by_user_id,
        "question_version_tag": question_version_tag,
    }
    new_assessment_sessions = models.AssessmentSessions(**record_to_be_added)
    db.add(new_assessment_sessions)
    db.commit()
    db.refresh(new_assessment_sessions)
    assessment_sessions_inserted_record = new_assessment_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "assessment_sessions_inserted_record": assessment_sessions_inserted_record
        },
    }
    return res


async def post_company_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostCompanyUsers,
):
    company_id: Union[int, float] = raw_data.company_id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    role: str = raw_data.role
    is_active: Union[int, float] = raw_data.is_active
    last_login_dt: str = convert_to_datetime(raw_data.last_login_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "full_name": full_name,
        "is_active": is_active,
        "company_id": company_id,
        "created_at_dt": created_at_dt,
        "last_login_dt": last_login_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_company_users = models.CompanyUsers(**record_to_be_added)
    db.add(new_company_users)
    db.commit()
    db.refresh(new_company_users)
    company_users_inserted_record = new_company_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_users_inserted_record": company_users_inserted_record},
    }
    return res


async def put_company_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCompanyUsersId,
):
    id: str = raw_data.id
    company_id: Union[int, float] = raw_data.company_id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    role: str = raw_data.role
    is_active: Union[int, float] = raw_data.is_active
    last_login_dt: str = convert_to_datetime(raw_data.last_login_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CompanyUsers)
    query = query.filter(and_(models.CompanyUsers.id == id))
    company_users_edited_record = query.first()

    if company_users_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "full_name": full_name,
            "is_active": is_active,
            "company_id": company_id,
            "created_at_dt": created_at_dt,
            "last_login_dt": last_login_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(company_users_edited_record, key, value)

        db.commit()

        db.refresh(company_users_edited_record)

        company_users_edited_record = (
            company_users_edited_record.to_dict()
            if hasattr(company_users_edited_record, "to_dict")
            else vars(company_users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_users_edited_record": company_users_edited_record},
    }
    return res


async def delete_company_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CompanyUsers)
    query = query.filter(and_(models.CompanyUsers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        company_users_deleted = record_to_delete.to_dict()
    else:
        company_users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"company_users_deleted": company_users_deleted},
    }
    return res


async def get_dashboard_metrics(
    request: Request,
    db: Session,
):

    query = db.query(models.DashboardMetrics)

    dashboard_metrics_all = query.all()
    dashboard_metrics_all = (
        [new_data.to_dict() for new_data in dashboard_metrics_all]
        if dashboard_metrics_all
        else dashboard_metrics_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dashboard_metrics_all": dashboard_metrics_all},
    }
    return res


async def get_dashboard_metrics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DashboardMetrics)
    query = query.filter(and_(models.DashboardMetrics.id == id))

    dashboard_metrics_one = query.first()

    dashboard_metrics_one = (
        (
            dashboard_metrics_one.to_dict()
            if hasattr(dashboard_metrics_one, "to_dict")
            else vars(dashboard_metrics_one)
        )
        if dashboard_metrics_one
        else dashboard_metrics_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dashboard_metrics_one": dashboard_metrics_one},
    }
    return res


async def post_dashboard_metrics(
    request: Request,
    db: Session,
    raw_data: schemas.PostDashboardMetrics,
):
    company_id: Union[int, float] = raw_data.company_id
    metric_date: str = convert_to_datetime(raw_data.metric_date)
    overall_compliance_score: float = raw_data.overall_compliance_score
    total_assessments_completed: Union[int, float] = (
        raw_data.total_assessments_completed
    )
    total_assessments_in_progress: Union[int, float] = (
        raw_data.total_assessments_in_progress
    )
    highest_risk_category: str = raw_data.highest_risk_category
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "company_id": company_id,
        "metric_date": metric_date,
        "created_at_dt": created_at_dt,
        "highest_risk_category": highest_risk_category,
        "overall_compliance_score": overall_compliance_score,
        "total_assessments_completed": total_assessments_completed,
        "total_assessments_in_progress": total_assessments_in_progress,
    }
    new_dashboard_metrics = models.DashboardMetrics(**record_to_be_added)
    db.add(new_dashboard_metrics)
    db.commit()
    db.refresh(new_dashboard_metrics)
    dashboard_metrics_inserted_record = new_dashboard_metrics.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "dashboard_metrics_inserted_record": dashboard_metrics_inserted_record
        },
    }
    return res


async def put_dashboard_metrics_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDashboardMetricsId,
):
    id: str = raw_data.id
    company_id: Union[int, float] = raw_data.company_id
    metric_date: str = convert_to_datetime(raw_data.metric_date)
    overall_compliance_score: float = raw_data.overall_compliance_score
    total_assessments_completed: Union[int, float] = (
        raw_data.total_assessments_completed
    )
    total_assessments_in_progress: Union[int, float] = (
        raw_data.total_assessments_in_progress
    )
    highest_risk_category: str = raw_data.highest_risk_category
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DashboardMetrics)
    query = query.filter(and_(models.DashboardMetrics.id == id))
    dashboard_metrics_edited_record = query.first()

    if dashboard_metrics_edited_record:
        for key, value in {
            "id": id,
            "company_id": company_id,
            "metric_date": metric_date,
            "created_at_dt": created_at_dt,
            "highest_risk_category": highest_risk_category,
            "overall_compliance_score": overall_compliance_score,
            "total_assessments_completed": total_assessments_completed,
            "total_assessments_in_progress": total_assessments_in_progress,
        }.items():
            setattr(dashboard_metrics_edited_record, key, value)

        db.commit()

        db.refresh(dashboard_metrics_edited_record)

        dashboard_metrics_edited_record = (
            dashboard_metrics_edited_record.to_dict()
            if hasattr(dashboard_metrics_edited_record, "to_dict")
            else vars(dashboard_metrics_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dashboard_metrics_edited_record": dashboard_metrics_edited_record},
    }
    return res


async def delete_dashboard_metrics_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DashboardMetrics)
    query = query.filter(and_(models.DashboardMetrics.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        dashboard_metrics_deleted = record_to_delete.to_dict()
    else:
        dashboard_metrics_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dashboard_metrics_deleted": dashboard_metrics_deleted},
    }
    return res


async def get_two_factor_tokens(
    request: Request,
    db: Session,
):

    query = db.query(models.TwoFactorTokens)

    two_factor_tokens_all = query.all()
    two_factor_tokens_all = (
        [new_data.to_dict() for new_data in two_factor_tokens_all]
        if two_factor_tokens_all
        else two_factor_tokens_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"two_factor_tokens_all": two_factor_tokens_all},
    }
    return res


async def post_companies(
    request: Request,
    db: Session,
    raw_data: schemas.PostCompanies,
):
    company_name: str = raw_data.company_name
    industry_sector: str = raw_data.industry_sector
    contact_email: str = raw_data.contact_email
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_active": is_active,
        "company_name": company_name,
        "contact_email": contact_email,
        "created_at_dt": created_at_dt,
        "industry_sector": industry_sector,
    }
    new_companies = models.Companies(**record_to_be_added)
    db.add(new_companies)
    db.commit()
    db.refresh(new_companies)
    companies_inserted_record = new_companies.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companies_inserted_record": companies_inserted_record},
    }
    return res


async def get_two_factor_tokens_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TwoFactorTokens)
    query = query.filter(and_(models.TwoFactorTokens.id == id))

    two_factor_tokens_one = query.first()

    two_factor_tokens_one = (
        (
            two_factor_tokens_one.to_dict()
            if hasattr(two_factor_tokens_one, "to_dict")
            else vars(two_factor_tokens_one)
        )
        if two_factor_tokens_one
        else two_factor_tokens_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"two_factor_tokens_one": two_factor_tokens_one},
    }
    return res


async def post_two_factor_tokens(
    request: Request,
    db: Session,
    raw_data: schemas.PostTwoFactorTokens,
):
    user_id: Union[int, float] = raw_data.user_id
    token_hash: str = raw_data.token_hash
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    is_used: Union[int, float] = raw_data.is_used
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_used": is_used,
        "user_id": user_id,
        "token_hash": token_hash,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
    }
    new_two_factor_tokens = models.TwoFactorTokens(**record_to_be_added)
    db.add(new_two_factor_tokens)
    db.commit()
    db.refresh(new_two_factor_tokens)
    two_factor_tokens_inserted_record = new_two_factor_tokens.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "two_factor_tokens_inserted_record": two_factor_tokens_inserted_record
        },
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def put_two_factor_tokens_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTwoFactorTokensId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    token_hash: str = raw_data.token_hash
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    is_used: Union[int, float] = raw_data.is_used
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TwoFactorTokens)
    query = query.filter(and_(models.TwoFactorTokens.id == id))
    two_factor_tokens_edited_record = query.first()

    if two_factor_tokens_edited_record:
        for key, value in {
            "id": id,
            "is_used": is_used,
            "user_id": user_id,
            "token_hash": token_hash,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
        }.items():
            setattr(two_factor_tokens_edited_record, key, value)

        db.commit()

        db.refresh(two_factor_tokens_edited_record)

        two_factor_tokens_edited_record = (
            two_factor_tokens_edited_record.to_dict()
            if hasattr(two_factor_tokens_edited_record, "to_dict")
            else vars(two_factor_tokens_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"two_factor_tokens_edited_record": two_factor_tokens_edited_record},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """fnascBh3sV3dmi-ZBDUi49TzHrv91aRHidp6p359Dg0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def delete_two_factor_tokens_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TwoFactorTokens)
    query = query.filter(and_(models.TwoFactorTokens.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        two_factor_tokens_deleted = record_to_delete.to_dict()
    else:
        two_factor_tokens_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"two_factor_tokens_deleted": two_factor_tokens_deleted},
    }
    return res


async def get_audit_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.AuditLogs)

    audit_logs_all = query.all()
    audit_logs_all = (
        [new_data.to_dict() for new_data in audit_logs_all]
        if audit_logs_all
        else audit_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_all": audit_logs_all},
    }
    return res


async def get_companies(
    request: Request,
    db: Session,
):

    query = db.query(models.Companies)

    companies_all = query.all()
    companies_all = (
        [new_data.to_dict() for new_data in companies_all]
        if companies_all
        else companies_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companies_all": companies_all},
    }
    return res


async def get_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    audit_logs_one = query.first()

    audit_logs_one = (
        (
            audit_logs_one.to_dict()
            if hasattr(audit_logs_one, "to_dict")
            else vars(audit_logs_one)
        )
        if audit_logs_one
        else audit_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_one": audit_logs_one},
    }
    return res


async def get_companies_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Companies)
    query = query.filter(and_(models.Companies.id == id))

    companies_one = query.first()

    companies_one = (
        (
            companies_one.to_dict()
            if hasattr(companies_one, "to_dict")
            else vars(companies_one)
        )
        if companies_one
        else companies_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companies_one": companies_one},
    }
    return res


async def put_companies_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCompaniesId,
):
    id: str = raw_data.id
    company_name: str = raw_data.company_name
    industry_sector: str = raw_data.industry_sector
    contact_email: str = raw_data.contact_email
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Companies)
    query = query.filter(and_(models.Companies.id == id))
    companies_edited_record = query.first()

    if companies_edited_record:
        for key, value in {
            "id": id,
            "is_active": is_active,
            "company_name": company_name,
            "contact_email": contact_email,
            "created_at_dt": created_at_dt,
            "industry_sector": industry_sector,
        }.items():
            setattr(companies_edited_record, key, value)

        db.commit()

        db.refresh(companies_edited_record)

        companies_edited_record = (
            companies_edited_record.to_dict()
            if hasattr(companies_edited_record, "to_dict")
            else vars(companies_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companies_edited_record": companies_edited_record},
    }
    return res


async def delete_companies_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Companies)
    query = query.filter(and_(models.Companies.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        companies_deleted = record_to_delete.to_dict()
    else:
        companies_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companies_deleted": companies_deleted},
    }
    return res


async def get_assessment_questions(
    request: Request,
    db: Session,
):

    query = db.query(models.AssessmentQuestions)

    assessment_questions_all = query.all()
    assessment_questions_all = (
        [new_data.to_dict() for new_data in assessment_questions_all]
        if assessment_questions_all
        else assessment_questions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assessment_questions_all": assessment_questions_all},
    }
    return res


async def get_assessment_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssessmentQuestions)
    query = query.filter(and_(models.AssessmentQuestions.id == id))

    assessment_questions_one = query.first()

    assessment_questions_one = (
        (
            assessment_questions_one.to_dict()
            if hasattr(assessment_questions_one, "to_dict")
            else vars(assessment_questions_one)
        )
        if assessment_questions_one
        else assessment_questions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assessment_questions_one": assessment_questions_one},
    }
    return res


async def post_assessment_questions(
    request: Request,
    db: Session,
    raw_data: schemas.PostAssessmentQuestions,
):
    category: str = raw_data.category
    question_text: str = raw_data.question_text
    response_type: str = raw_data.response_type
    weight: float = raw_data.weight
    dpdp_rule_reference: str = raw_data.dpdp_rule_reference
    version_tag: str = raw_data.version_tag
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "weight": weight,
        "category": category,
        "is_active": is_active,
        "version_tag": version_tag,
        "created_at_dt": created_at_dt,
        "question_text": question_text,
        "response_type": response_type,
        "updated_at_dt": updated_at_dt,
        "dpdp_rule_reference": dpdp_rule_reference,
    }
    new_assessment_questions = models.AssessmentQuestions(**record_to_be_added)
    db.add(new_assessment_questions)
    db.commit()
    db.refresh(new_assessment_questions)
    assessment_questions_inserted_record = new_assessment_questions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "assessment_questions_inserted_record": assessment_questions_inserted_record
        },
    }
    return res


async def put_assessment_questions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAssessmentQuestionsId,
):
    id: str = raw_data.id
    category: str = raw_data.category
    question_text: str = raw_data.question_text
    response_type: str = raw_data.response_type
    weight: float = raw_data.weight
    dpdp_rule_reference: str = raw_data.dpdp_rule_reference
    version_tag: str = raw_data.version_tag
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AssessmentQuestions)
    query = query.filter(and_(models.AssessmentQuestions.id == id))
    assessment_questions_edited_record = query.first()

    if assessment_questions_edited_record:
        for key, value in {
            "id": id,
            "weight": weight,
            "category": category,
            "is_active": is_active,
            "version_tag": version_tag,
            "created_at_dt": created_at_dt,
            "question_text": question_text,
            "response_type": response_type,
            "updated_at_dt": updated_at_dt,
            "dpdp_rule_reference": dpdp_rule_reference,
        }.items():
            setattr(assessment_questions_edited_record, key, value)

        db.commit()

        db.refresh(assessment_questions_edited_record)

        assessment_questions_edited_record = (
            assessment_questions_edited_record.to_dict()
            if hasattr(assessment_questions_edited_record, "to_dict")
            else vars(assessment_questions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "assessment_questions_edited_record": assessment_questions_edited_record
        },
    }
    return res


async def post_section_scores(
    request: Request,
    db: Session,
    raw_data: schemas.PostSectionScores,
):
    session_id: Union[int, float] = raw_data.session_id
    category: str = raw_data.category
    total_questions: Union[int, float] = raw_data.total_questions
    answered_questions: Union[int, float] = raw_data.answered_questions
    section_score: float = raw_data.section_score
    compliance_status: str = raw_data.compliance_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "category": category,
        "session_id": session_id,
        "created_at_dt": created_at_dt,
        "section_score": section_score,
        "updated_at_dt": updated_at_dt,
        "total_questions": total_questions,
        "compliance_status": compliance_status,
        "answered_questions": answered_questions,
    }
    new_section_scores = models.SectionScores(**record_to_be_added)
    db.add(new_section_scores)
    db.commit()
    db.refresh(new_section_scores)
    section_scores_inserted_record = new_section_scores.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"section_scores_inserted_record": section_scores_inserted_record},
    }
    return res


async def post_audit_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAuditLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    company_id: Union[int, float] = raw_data.company_id
    action_type: str = raw_data.action_type
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    action_detail: str = raw_data.action_detail
    ip_address: str = raw_data.ip_address
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "entity_id": entity_id,
        "company_id": company_id,
        "ip_address": ip_address,
        "action_type": action_type,
        "entity_type": entity_type,
        "action_detail": action_detail,
        "created_at_dt": created_at_dt,
    }
    new_audit_logs = models.AuditLogs(**record_to_be_added)
    db.add(new_audit_logs)
    db.commit()
    db.refresh(new_audit_logs)
    audit_logs_inserted_record = new_audit_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_inserted_record": audit_logs_inserted_record},
    }
    return res


async def put_audit_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAuditLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    company_id: Union[int, float] = raw_data.company_id
    action_type: str = raw_data.action_type
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    action_detail: str = raw_data.action_detail
    ip_address: str = raw_data.ip_address
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))
    audit_logs_edited_record = query.first()

    if audit_logs_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "entity_id": entity_id,
            "company_id": company_id,
            "ip_address": ip_address,
            "action_type": action_type,
            "entity_type": entity_type,
            "action_detail": action_detail,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(audit_logs_edited_record, key, value)

        db.commit()

        db.refresh(audit_logs_edited_record)

        audit_logs_edited_record = (
            audit_logs_edited_record.to_dict()
            if hasattr(audit_logs_edited_record, "to_dict")
            else vars(audit_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_edited_record": audit_logs_edited_record},
    }
    return res


async def delete_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        audit_logs_deleted = record_to_delete.to_dict()
    else:
        audit_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_deleted": audit_logs_deleted},
    }
    return res


async def delete_assessment_questions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssessmentQuestions)
    query = query.filter(and_(models.AssessmentQuestions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        assessment_questions_deleted = record_to_delete.to_dict()
    else:
        assessment_questions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assessment_questions_deleted": assessment_questions_deleted},
    }
    return res


async def put_assessment_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAssessmentSessionsId,
):
    id: str = raw_data.id
    company_id: Union[int, float] = raw_data.company_id
    initiated_by_user_id: Union[int, float] = raw_data.initiated_by_user_id
    status: str = raw_data.status
    overall_score: float = raw_data.overall_score
    question_version_tag: str = raw_data.question_version_tag
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AssessmentSessions)
    query = query.filter(and_(models.AssessmentSessions.id == id))
    assessment_sessions_edited_record = query.first()

    if assessment_sessions_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "company_id": company_id,
            "created_at_dt": created_at_dt,
            "overall_score": overall_score,
            "updated_at_dt": updated_at_dt,
            "submitted_at_dt": submitted_at_dt,
            "initiated_by_user_id": initiated_by_user_id,
            "question_version_tag": question_version_tag,
        }.items():
            setattr(assessment_sessions_edited_record, key, value)

        db.commit()

        db.refresh(assessment_sessions_edited_record)

        assessment_sessions_edited_record = (
            assessment_sessions_edited_record.to_dict()
            if hasattr(assessment_sessions_edited_record, "to_dict")
            else vars(assessment_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "assessment_sessions_edited_record": assessment_sessions_edited_record
        },
    }
    return res


async def delete_assessment_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssessmentSessions)
    query = query.filter(and_(models.AssessmentSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        assessment_sessions_deleted = record_to_delete.to_dict()
    else:
        assessment_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assessment_sessions_deleted": assessment_sessions_deleted},
    }
    return res


async def get_section_scores(
    request: Request,
    db: Session,
):

    query = db.query(models.SectionScores)

    section_scores_all = query.all()
    section_scores_all = (
        [new_data.to_dict() for new_data in section_scores_all]
        if section_scores_all
        else section_scores_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"section_scores_all": section_scores_all},
    }
    return res


async def get_section_scores_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SectionScores)
    query = query.filter(and_(models.SectionScores.id == id))

    section_scores_one = query.first()

    section_scores_one = (
        (
            section_scores_one.to_dict()
            if hasattr(section_scores_one, "to_dict")
            else vars(section_scores_one)
        )
        if section_scores_one
        else section_scores_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"section_scores_one": section_scores_one},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJwcy5qd29yZ0BnbWFpbC5jb20iLCAidXNlcl9pZCI6ICIzYzJhODllN2IwYzU0NGIwYjQ1ZGQ4MDdiMGZjN2Q0NSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJwcmFrYXNoc2h1a2xhIiwgInNpZ251cF9xdWVzdGlvbiI6IDAsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgyMTI1ODQ1LCAiZXhwaXJ5X3RpbWUiOiAxNzgyMTI1ODQ1fVlK7wiVZ8udyyblk9-iO89SxUYfbt4G12uyGPsIlu_BSIo7EYqohsz-0COVQP_tTaXxCYoaT8fnIAfdQqk0rAA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_0c835b58a9434b7b8d93c6d6d35a228d",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """fnascBh3sV3dmi-ZBDUi49TzHrv91aRHidp6p359Dg0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_section_scores_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSectionScoresId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    category: str = raw_data.category
    total_questions: Union[int, float] = raw_data.total_questions
    answered_questions: Union[int, float] = raw_data.answered_questions
    section_score: float = raw_data.section_score
    compliance_status: str = raw_data.compliance_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SectionScores)
    query = query.filter(and_(models.SectionScores.id == id))
    section_scores_edited_record = query.first()

    if section_scores_edited_record:
        for key, value in {
            "id": id,
            "category": category,
            "session_id": session_id,
            "created_at_dt": created_at_dt,
            "section_score": section_score,
            "updated_at_dt": updated_at_dt,
            "total_questions": total_questions,
            "compliance_status": compliance_status,
            "answered_questions": answered_questions,
        }.items():
            setattr(section_scores_edited_record, key, value)

        db.commit()

        db.refresh(section_scores_edited_record)

        section_scores_edited_record = (
            section_scores_edited_record.to_dict()
            if hasattr(section_scores_edited_record, "to_dict")
            else vars(section_scores_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"section_scores_edited_record": section_scores_edited_record},
    }
    return res


async def get_assessment_responses(
    request: Request,
    db: Session,
):

    query = db.query(models.AssessmentResponses)

    assessment_responses_all = query.all()
    assessment_responses_all = (
        [new_data.to_dict() for new_data in assessment_responses_all]
        if assessment_responses_all
        else assessment_responses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assessment_responses_all": assessment_responses_all},
    }
    return res


async def delete_section_scores_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SectionScores)
    query = query.filter(and_(models.SectionScores.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        section_scores_deleted = record_to_delete.to_dict()
    else:
        section_scores_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"section_scores_deleted": section_scores_deleted},
    }
    return res


async def get_session_tokens(
    request: Request,
    db: Session,
):

    query = db.query(models.SessionTokens)

    session_tokens_all = query.all()
    session_tokens_all = (
        [new_data.to_dict() for new_data in session_tokens_all]
        if session_tokens_all
        else session_tokens_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_tokens_all": session_tokens_all},
    }
    return res


async def get_assessment_responses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssessmentResponses)
    query = query.filter(and_(models.AssessmentResponses.id == id))

    assessment_responses_one = query.first()

    assessment_responses_one = (
        (
            assessment_responses_one.to_dict()
            if hasattr(assessment_responses_one, "to_dict")
            else vars(assessment_responses_one)
        )
        if assessment_responses_one
        else assessment_responses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assessment_responses_one": assessment_responses_one},
    }
    return res


async def post_assessment_responses(
    request: Request,
    db: Session,
    raw_data: schemas.PostAssessmentResponses,
):
    session_id: Union[int, float] = raw_data.session_id
    question_id: Union[int, float] = raw_data.question_id
    response_value: str = raw_data.response_value
    evidence_file_url: str = raw_data.evidence_file_url
    comments: str = raw_data.comments
    compliance_score: float = raw_data.compliance_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "comments": comments,
        "session_id": session_id,
        "question_id": question_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "response_value": response_value,
        "compliance_score": compliance_score,
        "evidence_file_url": evidence_file_url,
    }
    new_assessment_responses = models.AssessmentResponses(**record_to_be_added)
    db.add(new_assessment_responses)
    db.commit()
    db.refresh(new_assessment_responses)
    assessment_responses_inserted_record = new_assessment_responses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "assessment_responses_inserted_record": assessment_responses_inserted_record
        },
    }
    return res


async def put_assessment_responses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAssessmentResponsesId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    question_id: Union[int, float] = raw_data.question_id
    response_value: str = raw_data.response_value
    evidence_file_url: str = raw_data.evidence_file_url
    comments: str = raw_data.comments
    compliance_score: float = raw_data.compliance_score
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AssessmentResponses)
    query = query.filter(and_(models.AssessmentResponses.id == id))
    assessment_responses_edited_record = query.first()

    if assessment_responses_edited_record:
        for key, value in {
            "id": id,
            "comments": comments,
            "session_id": session_id,
            "question_id": question_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "response_value": response_value,
            "compliance_score": compliance_score,
            "evidence_file_url": evidence_file_url,
        }.items():
            setattr(assessment_responses_edited_record, key, value)

        db.commit()

        db.refresh(assessment_responses_edited_record)

        assessment_responses_edited_record = (
            assessment_responses_edited_record.to_dict()
            if hasattr(assessment_responses_edited_record, "to_dict")
            else vars(assessment_responses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "assessment_responses_edited_record": assessment_responses_edited_record
        },
    }
    return res


async def delete_assessment_responses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssessmentResponses)
    query = query.filter(and_(models.AssessmentResponses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        assessment_responses_deleted = record_to_delete.to_dict()
    else:
        assessment_responses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assessment_responses_deleted": assessment_responses_deleted},
    }
    return res


async def get_session_tokens_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionTokens)
    query = query.filter(and_(models.SessionTokens.id == id))

    session_tokens_one = query.first()

    session_tokens_one = (
        (
            session_tokens_one.to_dict()
            if hasattr(session_tokens_one, "to_dict")
            else vars(session_tokens_one)
        )
        if session_tokens_one
        else session_tokens_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_tokens_one": session_tokens_one},
    }
    return res


async def post_session_tokens(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessionTokens,
):
    user_id: Union[int, float] = raw_data.user_id
    token_hash: str = raw_data.token_hash
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    is_revoked: Union[int, float] = raw_data.is_revoked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_revoked": is_revoked,
        "token_hash": token_hash,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
    }
    new_session_tokens = models.SessionTokens(**record_to_be_added)
    db.add(new_session_tokens)
    db.commit()
    db.refresh(new_session_tokens)
    session_tokens_inserted_record = new_session_tokens.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_tokens_inserted_record": session_tokens_inserted_record},
    }
    return res


async def put_session_tokens_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionTokensId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    token_hash: str = raw_data.token_hash
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    is_revoked: Union[int, float] = raw_data.is_revoked
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SessionTokens)
    query = query.filter(and_(models.SessionTokens.id == id))
    session_tokens_edited_record = query.first()

    if session_tokens_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_revoked": is_revoked,
            "token_hash": token_hash,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
        }.items():
            setattr(session_tokens_edited_record, key, value)

        db.commit()

        db.refresh(session_tokens_edited_record)

        session_tokens_edited_record = (
            session_tokens_edited_record.to_dict()
            if hasattr(session_tokens_edited_record, "to_dict")
            else vars(session_tokens_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_tokens_edited_record": session_tokens_edited_record},
    }
    return res


async def delete_session_tokens_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionTokens)
    query = query.filter(and_(models.SessionTokens.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        session_tokens_deleted = record_to_delete.to_dict()
    else:
        session_tokens_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_tokens_deleted": session_tokens_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """fnascBh3sV3dmi-ZBDUi49TzHrv91aRHidp6p359Dg0=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
