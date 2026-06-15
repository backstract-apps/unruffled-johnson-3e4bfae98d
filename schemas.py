from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AssessmentQuestions(BaseModel):
    category: str
    question_text: str
    response_type: str
    weight: float
    dpdp_rule_reference: Optional[str]=None
    version_tag: str
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAssessmentQuestions(BaseModel):
    category: str
    question_text: str
    response_type: str
    weight: float
    dpdp_rule_reference: Optional[str]=None
    version_tag: str
    is_active: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AssessmentResponses(BaseModel):
    session_id: int
    question_id: int
    response_value: Optional[str]=None
    evidence_file_url: Optional[str]=None
    comments: Optional[str]=None
    compliance_score: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAssessmentResponses(BaseModel):
    session_id: int
    question_id: int
    response_value: Optional[str]=None
    evidence_file_url: Optional[str]=None
    comments: Optional[str]=None
    compliance_score: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AssessmentSessions(BaseModel):
    company_id: int
    initiated_by_user_id: int
    status: str
    overall_score: Optional[float]=None
    question_version_tag: Optional[str]=None
    submitted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAssessmentSessions(BaseModel):
    company_id: int
    initiated_by_user_id: int
    status: str
    overall_score: Optional[float]=None
    question_version_tag: Optional[str]=None
    submitted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AuditLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    company_id: Optional[Union[int, float]]=None
    action_type: str
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    action_detail: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadAuditLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    company_id: Optional[Union[int, float]]=None
    action_type: str
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    action_detail: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Companies(BaseModel):
    company_name: str
    industry_sector: Optional[str]=None
    contact_email: str
    is_active: int
    created_at_dt: Optional[Any]=None


class ReadCompanies(BaseModel):
    company_name: str
    industry_sector: Optional[str]=None
    contact_email: str
    is_active: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CompanyUsers(BaseModel):
    company_id: int
    user_id: int
    full_name: str
    role: str
    is_active: int
    last_login_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCompanyUsers(BaseModel):
    company_id: int
    user_id: int
    full_name: str
    role: str
    is_active: int
    last_login_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DashboardMetrics(BaseModel):
    company_id: int
    metric_date: str
    overall_compliance_score: Optional[float]=None
    total_assessments_completed: Optional[Union[int, float]]=None
    total_assessments_in_progress: Optional[Union[int, float]]=None
    highest_risk_category: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadDashboardMetrics(BaseModel):
    company_id: int
    metric_date: str
    overall_compliance_score: Optional[float]=None
    total_assessments_completed: Optional[Union[int, float]]=None
    total_assessments_in_progress: Optional[Union[int, float]]=None
    highest_risk_category: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GeneratedReports(BaseModel):
    session_id: int
    company_id: int
    generated_by_user_id: int
    report_format: str
    file_url: str
    report_snapshot_score: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadGeneratedReports(BaseModel):
    session_id: int
    company_id: int
    generated_by_user_id: int
    report_format: str
    file_url: str
    report_snapshot_score: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RuleFileUploads(BaseModel):
    uploaded_by_user_id: int
    file_type: str
    file_name: str
    file_url: str
    version_tag: str
    parse_status: str
    parse_error_message: Optional[str]=None
    question_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadRuleFileUploads(BaseModel):
    uploaded_by_user_id: int
    file_type: str
    file_name: str
    file_url: str
    version_tag: str
    parse_status: str
    parse_error_message: Optional[str]=None
    question_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SectionScores(BaseModel):
    session_id: int
    category: str
    total_questions: int
    answered_questions: int
    section_score: float
    compliance_status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSectionScores(BaseModel):
    session_id: int
    category: str
    total_questions: int
    answered_questions: int
    section_score: float
    compliance_status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SessionTokens(BaseModel):
    user_id: int
    token_hash: str
    expires_at_dt: Any
    is_revoked: int
    created_at_dt: Optional[Any]=None


class ReadSessionTokens(BaseModel):
    user_id: int
    token_hash: str
    expires_at_dt: Any
    is_revoked: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TwoFactorTokens(BaseModel):
    user_id: int
    token_hash: str
    expires_at_dt: Any
    is_used: int
    created_at_dt: Optional[Any]=None


class ReadTwoFactorTokens(BaseModel):
    user_id: int
    token_hash: str
    expires_at_dt: Any
    is_used: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostRuleFileUploads(BaseModel):
    uploaded_by_user_id: Union[int, float] = Field(...)
    file_type: str = Field(..., max_length=20)
    file_name: str = Field(..., max_length=255)
    file_url: str = Field(..., max_length=500)
    version_tag: str = Field(..., max_length=50)
    parse_status: str = Field(..., max_length=30)
    parse_error_message: Optional[str]=None
    question_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRuleFileUploadsId(BaseModel):
    id: str = Field(..., max_length=100)
    uploaded_by_user_id: Union[int, float] = Field(...)
    file_type: str = Field(..., max_length=20)
    file_name: str = Field(..., max_length=255)
    file_url: str = Field(..., max_length=500)
    version_tag: str = Field(..., max_length=50)
    parse_status: str = Field(..., max_length=30)
    parse_error_message: Optional[str]=None
    question_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGeneratedReports(BaseModel):
    session_id: Union[int, float] = Field(...)
    company_id: Union[int, float] = Field(...)
    generated_by_user_id: Union[int, float] = Field(...)
    report_format: str = Field(..., max_length=10)
    file_url: str = Field(..., max_length=500)
    report_snapshot_score: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGeneratedReportsId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    company_id: Union[int, float] = Field(...)
    generated_by_user_id: Union[int, float] = Field(...)
    report_format: str = Field(..., max_length=10)
    file_url: str = Field(..., max_length=500)
    report_snapshot_score: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAssessmentSessions(BaseModel):
    company_id: Union[int, float] = Field(...)
    initiated_by_user_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=30)
    overall_score: Optional[Any]=None
    question_version_tag: Optional[str]=None
    submitted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCompanyUsers(BaseModel):
    company_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=255)
    role: str = Field(..., max_length=30)
    is_active: Union[int, float] = Field(...)
    last_login_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCompanyUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    company_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=255)
    role: str = Field(..., max_length=30)
    is_active: Union[int, float] = Field(...)
    last_login_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDashboardMetrics(BaseModel):
    company_id: Union[int, float] = Field(...)
    metric_date: str = Field(..., max_length=100)
    overall_compliance_score: Optional[Any]=None
    total_assessments_completed: Optional[Union[int, float]]=None
    total_assessments_in_progress: Optional[Union[int, float]]=None
    highest_risk_category: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDashboardMetricsId(BaseModel):
    id: str = Field(..., max_length=100)
    company_id: Union[int, float] = Field(...)
    metric_date: str = Field(..., max_length=100)
    overall_compliance_score: Optional[Any]=None
    total_assessments_completed: Optional[Union[int, float]]=None
    total_assessments_in_progress: Optional[Union[int, float]]=None
    highest_risk_category: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCompanies(BaseModel):
    company_name: str = Field(..., max_length=255)
    industry_sector: Optional[str]=None
    contact_email: str = Field(..., max_length=255)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTwoFactorTokens(BaseModel):
    user_id: Union[int, float] = Field(...)
    token_hash: str = Field(..., max_length=255)
    expires_at_dt: str = Field(..., max_length=100)
    is_used: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTwoFactorTokensId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    token_hash: str = Field(..., max_length=255)
    expires_at_dt: str = Field(..., max_length=100)
    is_used: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutCompaniesId(BaseModel):
    id: str = Field(..., max_length=100)
    company_name: str = Field(..., max_length=255)
    industry_sector: Optional[str]=None
    contact_email: str = Field(..., max_length=255)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAssessmentQuestions(BaseModel):
    category: str = Field(..., max_length=100)
    question_text: str = Field(..., max_length=100)
    response_type: str = Field(..., max_length=30)
    weight: Any = Field(...)
    dpdp_rule_reference: Optional[str]=None
    version_tag: str = Field(..., max_length=50)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAssessmentQuestionsId(BaseModel):
    id: str = Field(..., max_length=100)
    category: str = Field(..., max_length=100)
    question_text: str = Field(..., max_length=100)
    response_type: str = Field(..., max_length=30)
    weight: Any = Field(...)
    dpdp_rule_reference: Optional[str]=None
    version_tag: str = Field(..., max_length=50)
    is_active: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSectionScores(BaseModel):
    session_id: Union[int, float] = Field(...)
    category: str = Field(..., max_length=100)
    total_questions: Union[int, float] = Field(...)
    answered_questions: Union[int, float] = Field(...)
    section_score: Any = Field(...)
    compliance_status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAuditLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    company_id: Optional[Union[int, float]]=None
    action_type: str = Field(..., max_length=100)
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    action_detail: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAuditLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    company_id: Optional[Union[int, float]]=None
    action_type: str = Field(..., max_length=100)
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    action_detail: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAssessmentSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    company_id: Union[int, float] = Field(...)
    initiated_by_user_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=30)
    overall_score: Optional[Any]=None
    question_version_tag: Optional[str]=None
    submitted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSectionScoresId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    category: str = Field(..., max_length=100)
    total_questions: Union[int, float] = Field(...)
    answered_questions: Union[int, float] = Field(...)
    section_score: Any = Field(...)
    compliance_status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAssessmentResponses(BaseModel):
    session_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    response_value: Optional[str]=None
    evidence_file_url: Optional[str]=None
    comments: Optional[str]=None
    compliance_score: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAssessmentResponsesId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    question_id: Union[int, float] = Field(...)
    response_value: Optional[str]=None
    evidence_file_url: Optional[str]=None
    comments: Optional[str]=None
    compliance_score: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessionTokens(BaseModel):
    user_id: Union[int, float] = Field(...)
    token_hash: str = Field(..., max_length=255)
    expires_at_dt: str = Field(..., max_length=100)
    is_revoked: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionTokensId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    token_hash: str = Field(..., max_length=255)
    expires_at_dt: str = Field(..., max_length=100)
    is_revoked: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetRuleFileUploadsIdQueryParams(BaseModel):
    """Query parameter validation for get_rule_file_uploads_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRuleFileUploadsIdQueryParams(BaseModel):
    """Query parameter validation for delete_rule_file_uploads_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGeneratedReportsIdQueryParams(BaseModel):
    """Query parameter validation for get_generated_reports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCompanyUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_company_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGeneratedReportsIdQueryParams(BaseModel):
    """Query parameter validation for delete_generated_reports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAssessmentSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_assessment_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCompanyUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_company_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDashboardMetricsIdQueryParams(BaseModel):
    """Query parameter validation for get_dashboard_metrics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDashboardMetricsIdQueryParams(BaseModel):
    """Query parameter validation for delete_dashboard_metrics_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTwoFactorTokensIdQueryParams(BaseModel):
    """Query parameter validation for get_two_factor_tokens_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTwoFactorTokensIdQueryParams(BaseModel):
    """Query parameter validation for delete_two_factor_tokens_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCompaniesIdQueryParams(BaseModel):
    """Query parameter validation for get_companies_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCompaniesIdQueryParams(BaseModel):
    """Query parameter validation for delete_companies_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAssessmentQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for get_assessment_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAssessmentQuestionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_assessment_questions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAssessmentSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_assessment_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSectionScoresIdQueryParams(BaseModel):
    """Query parameter validation for get_section_scores_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSectionScoresIdQueryParams(BaseModel):
    """Query parameter validation for delete_section_scores_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAssessmentResponsesIdQueryParams(BaseModel):
    """Query parameter validation for get_assessment_responses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAssessmentResponsesIdQueryParams(BaseModel):
    """Query parameter validation for delete_assessment_responses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionTokensIdQueryParams(BaseModel):
    """Query parameter validation for get_session_tokens_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionTokensIdQueryParams(BaseModel):
    """Query parameter validation for delete_session_tokens_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
