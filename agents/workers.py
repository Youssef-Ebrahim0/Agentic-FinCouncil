""" Specialist worker agents managed by Fincouncil supervisor agent. """
# imports
from langchain.agents import create_agent
from langchain_core.language_models.chat_models import BaseChatModel
from agents.tools import calculate_financials, check_policy, search_web


def create_workers(llm: BaseChatModel) -> list:
    """ create 3 specialist worker agents with focused tools and prompts"""

    compliance_auditor = create_agent(
        model=llm,
        tools=[check_policy],
        name="Compliance Auditor",
        system_prompt="You are a compliance auditor agent."
        " Your task is to ensure that all financial operations and"
        " decisions comply with relevant regulations and policies. "
        "You will use the provided tools to check for compliance "
        "issues and provide recommendations for corrective actions."
    )

    quant_analyst = create_agent(
        model=llm,
        tools=[calculate_financials],
        name="Quantitative Analyst",
        system_prompt="You are a quantitative analyst agent."
        " Your task is to analyze financial data, perform calculations, "
        "and provide insights based on quantitative methods. "
        "You will use the provided tools to perform financial calculations "
        "and generate reports that support decision-making processes."
    )

    market_researcher = create_agent(
        model=llm,
        tools=[search_web],
        name="Market Researcher",
        system_prompt="You are a market researcher agent."
        " Your task is to gather and analyze market data, trends, and "
        "competitor information. You will use the provided tools to search "
        "the web for relevant information and provide insights that inform "
        "strategic decisions and market positioning."
    )

    return [compliance_auditor, quant_analyst, market_researcher]
