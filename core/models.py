# Imports
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class ProposalInput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    title: str
    department: str
    vendor: str = Field(..., alias="vendor_name")
    amount: float = Field(..., alias="amount_usd")
    expected_annual_benefit: float = Field(...,
                                           alias="expected_annual_benefit_usd")
    project_years: int
    description: str


class FinancialMetrics(BaseModel):
    """deterministic financial calculation output produced by python tools"""

    total_cost: float = Field(..., description="total cost of proposal")
    total_benefit: float = Field(..., description="total benefit of proposal")
    net_benefit: float = Field(..., description="net benefit of proposal")
    roi: float | None = Field(
        default=None, description="return on investment of proposal")
    payback_months: float | None = Field(
        default=None, description="payback period in months of proposal")
    npv: float = Field(..., description="net present value of proposal")


class DecisionMemo(BaseModel):
    """structured decision memo output"""

    decision: Literal[
        "APPROVE", "APPROVE_WITH_CONDITIONS", "REJECT", "ESCALATE"
    ] = Field(..., description="decision of proposal")
    risk_level: Literal["LOW", "MEDIUM",
                        "HIGH"] = Field(..., description="risk level of proposal")
    doa_tier: str = Field(...,
                          description="delegation of authority tier of proposal")
    needs_human_review: bool = Field(...,
                                     description="whether proposal needs human review")
    signoff_reason: str = Field(
        default="", description="reason for human review")
    executive_summary: str = Field(...,
                                   description="executive summary of proposal")
    compliance_findings: list[str] = Field(default_factory=list)
    financial_findings: list[str] = Field(default_factory=list)
    market_finding: list[str] = Field(default_factory=list)
    recommended_action: list[str] = Field(default_factory=list)


class AgentStepTrace(BaseModel):
    """human-readable log entry of one agent tool for ui and cli display"""

    speaker: str = Field(..., description="speaker of agent step trace")
    step_type: str = Field(..., description="step type of agent step trace")
    content: str = Field(..., description="content of agent step trace")


class CouncilResult(BaseModel):
    """complete output returned by ai council for a proposal"""

    proposal: ProposalInput
    memo: DecisionMemo
    metrics: FinancialMetrics | None = None
    trace: list[AgentStepTrace] = Field(default_factory=list)
    run_id: str | None = None
