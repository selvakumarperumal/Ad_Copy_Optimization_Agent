"""
Ad Copy Optimization Agent using Pydantic_AI and Pydantic_Graph
Analyzes past ad campaign performance to generate optimized ad copy variations.
"""

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings
from pydantic_graph import Graph, GraphRunContext, End, BaseNode
from typing import List, Optional
from dotenv import load_dotenv
from pydantic_ai import Agent, RunContext
from pydantic_ai.models.mistral import MistralModel, MistralModelSettings
from pydantic_ai.providers.mistral import MistralProvider
from dataclasses import dataclass, field

# Load environment variables from .env file

load_dotenv("./.env", override=True)

# Load Mistral model settings from environment variables

class MistralSettings(BaseSettings):
    mistral_api_key: str
    mistral_model_name: str
    temperature: float 

# Data Models

class CampaignMetrics(BaseModel):
    """Performance metrics for an ad campaign"""
    campaign_id: str
    ad_copy: str
    impressions: int
    clicks: int
    conversions: int
    ctr: float = Field(description="Click-through rate")
    cvr: float = Field(description="Conversion rate")
    cost_per_click: float
    roi: float = Field(description="Return on investment")

class ProductInfo(BaseModel):
    """Product information for ad generation"""
    name: str
    description: str    
    key_features: List[str]
    target_audience: str
    price_range: Optional[str] = None
    unique_selling_points: List[str]

class AdVariation(BaseModel):
    """Generated ad copy variation"""
    headline: str = Field(description="Compelling headline (max 60 chars)")
    body: str = Field(description="Ad body text (max 150 chars)")
    call_to_action: str = Field(description="Strong CTA")
    optimization_rationale: str = Field(
        description="Why this variation should perform better"
    )
    estimated_performance_lift: str = Field(
        description="Expected improvement over baseline"
    )

class AdOptimizationResult(BaseModel):
    """Complete optimization results"""
    performance_insights: str = Field(
        description="Key insights from campaign analysis"
    )
    top_performing_elements: List[str] = Field(
        description="Elements that drove success"
    )
    areas_for_improvement: List[str] = Field(
        description="Underperforming aspects"
    )
    optimized_ad_variations: List[AdVariation] = Field(
        description="List of newly generated ad variations"
    )

# Graph State Model

class AdOptimizationState(BaseModel):
    """State that flows through the optimization graph"""
    campaign_data: List[CampaignMetrics]
    product_info: ProductInfo
    optimization_goal: str = "conversions"

# Agent

class AdOptimizationAgent(Agent):
    def __init__(self):
        config = MistralSettings()

        provider = MistralProvider(api_key=config.mistral_api_key)
        model_settings = MistralModelSettings(temperature=config.temperature)
        model = MistralModel(
            model_name=config.mistral_model_name,
            provider=provider
            )
        prompt = """
        You are an expert ad copywriter and optimization specialist.

        Your role is to:
        1. Analyze past ad campaign performance data.
        2. Identify patterns and insights that led to high performance.
        3. Identify high-performing copy elements (words, phrases, CTAs).
        4. Understand what resonates (deeply connects) with the target audience.
        5. Generate new ad copy variations that incorporate winning elements.
        6. Optimize for the specified goal (clicks, conversions, ROI).

        When analyzing compaigns:
        - Look for the patterns in top performer vs low performers.
        - Note which emotional triggers worked best, value props, CTAs.
        - Consider ad length, tone, specificity.

        When generating new variations:
        - Use proven high-performing elements.
        - Test different combinations of headlines, body text, CTAs.
        - Experiment with different angles and value propositions.
        - Ensure headlines are attention-grabbing and specific.
        - keep CTAs clear and action-oriented.
        - Vary the approach across variations to test different strategies.

        """
        
        super().__init__(
            model=model,
            model_settings=model_settings,
            system_prompt=prompt,
            output_type=AdOptimizationResult # type: ignore
            ) # type: ignore

@dataclass
class AdOptimizationAgentNode(BaseNode[AdOptimizationState, AdOptimizationResult, None]):
    agent: AdOptimizationAgent = field(default_factory=AdOptimizationAgent)

    async def run(self, ctx: GraphRunContext[AdOptimizationState]) -> End[AdOptimizationResult]:
        state = ctx.state
        
        # Create input for the agent based on current state
        input_prompt = f"""
        Analyze the following campaign data and generate optimized ad variations:
        
        Product: {state.product_info.name}
        Description: {state.product_info.description}
        Target Audience: {state.product_info.target_audience}
        
        Campaign Performance Data:
        {[f"Campaign {c.campaign_id}: {c.ad_copy} (CTR: {c.ctr}, CVR: {c.cvr}, ROI: {c.roi}, impressions: {c.impressions}, conversions: {c.conversions}, clicks: {c.clicks})" for c in state.campaign_data]}
        
        Generate 3-4 optimized variations with performance insights.
        """
        
        # Run the agent
        result = await self.agent.run(input_prompt)
        
        # Return the result wrapped in End to signal completion
        return End(result.output)
    
# Create the Graph
async def main():
    graph = Graph(
        nodes=(AdOptimizationAgentNode,),

    )

    # Example input data
    example_campaigns = [
        CampaignMetrics(
            campaign_id="C1",
            ad_copy="Buy the best running shoes now!",
            impressions=10000,
            clicks=500,
            conversions=50,
            ctr=0.05,
            cvr=0.1,
            cost_per_click=0.5,
            roi=1.2
        ),
        CampaignMetrics(
            campaign_id="C2",
            ad_copy="Limited time offer on sports gear.",
            impressions=8000,
            clicks=300,
            conversions=20,
            ctr=0.0375,
            cvr=0.0667,
            cost_per_click=0.6,
            roi=0.8
        ),
        CampaignMetrics(
            campaign_id="C3",
            ad_copy="Upgrade your workout with our new apparel.",
            impressions=12000,
            clicks=600,
            conversions=80,
            ctr=0.05,
            cvr=0.1333,
            cost_per_click=0.4,
            roi=1.5
        ),
        CampaignMetrics(
            campaign_id="C4",
            ad_copy="Get fit with our exclusive fitness plans.",
            impressions=9000,
            clicks=450,
            conversions=30,
            ctr=0.05,
            cvr=0.0667,
            cost_per_click=0.55,
            roi=1.0
        )
    ]

    example_product = ProductInfo(
        name="UltraRun Shoes",
        description="High-performance running shoes designed for comfort and speed.",
        key_features=["Lightweight", "Breathable material", "Durable sole", "Ergonomic design"],
        target_audience="Runners and fitness enthusiasts",
        price_range="$100-$150",
        unique_selling_points=["Endorsed by top athletes", "Award-winning design"]
    )

    initial_state = AdOptimizationState(
        campaign_data=example_campaigns,
        product_info=example_product,
        optimization_goal="conversions"
    )

    # Run the graph
    result = await graph.run(start_node=AdOptimizationAgentNode(), state=initial_state)
    print("Performance Insights and Optimized Ad Variations:\n")
    print(result.output.performance_insights)
    print("\nOptimized Ad Variations:")
    for idx, variation in enumerate(result.output.optimized_ad_variations, 1):
        print(f"\nVariation {idx}:")
        print(f"Headline: {variation.headline}")
        print(f"Body: {variation.body}")
        print(f"Call to Action: {variation.call_to_action}")
        print(f"Rationale: {variation.optimization_rationale}")
        print(f"Estimated Lift: {variation.estimated_performance_lift}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())