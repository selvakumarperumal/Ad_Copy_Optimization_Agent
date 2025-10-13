"""
Ad Copy Optimization Agent using PydanticAI
Analyzes campaign performance and generates optimized ad variations
"""

from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext
from typing import List, Dict, Optional
from dataclasses import dataclass
import json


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
    generated_variations: List[AdVariation] = Field(
        description="3-5 optimized ad variations"
    )


# Agent Dependencies
@dataclass
class AdOptimizationDeps:
    """Dependencies for the ad optimization agent"""
    campaign_data: List[CampaignMetrics]
    product_info: ProductInfo
    optimization_goal: str = "conversions"  # Options: clicks, conversions, roi


# Create the Agent
ad_optimizer = Agent(
    'openai:gpt-4o',  # or 'anthropic:claude-sonnet-4-5'
    deps_type=AdOptimizationDeps,
    result_type=AdOptimizationResult,
    system_prompt="""You are an expert ad copywriting and optimization agent.
    
Your role is to:
1. Analyze past campaign performance data to identify patterns
2. Identify high-performing copy elements (words, phrases, CTAs)
3. Understand what resonates with the target audience
4. Generate new ad variations that incorporate winning elements
5. Optimize for the specified goal (clicks, conversions, or ROI)

When analyzing campaigns:
- Look for patterns in top performers vs. poor performers
- Note which emotional triggers, value propositions, and CTAs work best
- Consider ad length, tone, and specificity

When generating new variations:
- Use proven high-performing elements
- Test different angles and value propositions
- Ensure headlines are attention-grabbing and specific
- Keep CTAs clear and action-oriented
- Vary the approach across variations to test different strategies
- Stay within character limits (headline: 60, body: 150)

Be data-driven and explain your reasoning clearly."""
)


@ad_optimizer.system_prompt
async def add_context(ctx: RunContext[AdOptimizationDeps]) -> str:
    """Add campaign data and product context to the system prompt"""
    deps = ctx.deps
    
    # Analyze campaign data
    sorted_campaigns = sorted(
        deps.campaign_data, 
        key=lambda x: getattr(x, deps.optimization_goal),
        reverse=True
    )
    
    top_performers = sorted_campaigns[:3]
    poor_performers = sorted_campaigns[-3:]
    
    context = f"""
OPTIMIZATION GOAL: Maximize {deps.optimization_goal}

PRODUCT INFORMATION:
- Name: {deps.product_info.name}
- Description: {deps.product_info.description}
- Target Audience: {deps.product_info.target_audience}
- Key Features: {', '.join(deps.product_info.key_features)}
- USPs: {', '.join(deps.product_info.unique_selling_points)}
"""
    
    if deps.product_info.price_range:
        context += f"- Price Range: {deps.product_info.price_range}\n"
    
    context += f"\nTOP PERFORMING CAMPAIGNS (by {deps.optimization_goal}):\n"
    for i, camp in enumerate(top_performers, 1):
        context += f"""
Campaign {i}:
- Copy: "{camp.ad_copy}"
- CTR: {camp.ctr:.2%}, CVR: {camp.cvr:.2%}, ROI: {camp.roi:.2f}x
- Clicks: {camp.clicks}, Conversions: {camp.conversions}
"""
    
    context += f"\nPOOR PERFORMING CAMPAIGNS:\n"
    for i, camp in enumerate(poor_performers, 1):
        context += f"""
Campaign {i}:
- Copy: "{camp.ad_copy}"
- CTR: {camp.ctr:.2%}, CVR: {camp.cvr:.2%}, ROI: {camp.roi:.2f}x
"""
    
    return context


# Helper Functions
async def optimize_ad_copy(
    campaign_data: List[CampaignMetrics],
    product_info: ProductInfo,
    optimization_goal: str = "conversions"
) -> AdOptimizationResult:
    """
    Main function to optimize ad copy based on historical performance
    
    Args:
        campaign_data: List of past campaign performance metrics
        product_info: Information about the product to advertise
        optimization_goal: What to optimize for (clicks, conversions, roi)
    
    Returns:
        AdOptimizationResult with insights and new variations
    """
    deps = AdOptimizationDeps(
        campaign_data=campaign_data,
        product_info=product_info,
        optimization_goal=optimization_goal
    )
    
    result = await ad_optimizer.run(
        "Analyze the campaign performance data and generate 4 optimized ad variations.",
        deps=deps
    )
    
    return result.data


# Example Usage
async def main():
    """Example of how to use the Ad Copy Optimization Agent"""
    
    # Sample campaign data
    campaign_data = [
        CampaignMetrics(
            campaign_id="C001",
            ad_copy="Get 50% off premium shoes. Limited time offer!",
            impressions=10000,
            clicks=450,
            conversions=45,
            ctr=0.045,
            cvr=0.10,
            cost_per_click=0.50,
            roi=3.5
        ),
        CampaignMetrics(
            campaign_id="C002",
            ad_copy="Comfortable shoes for all-day wear. Shop now.",
            impressions=10000,
            clicks=280,
            conversions=35,
            ctr=0.028,
            cvr=0.125,
            cost_per_click=0.50,
            roi=4.2
        ),
        CampaignMetrics(
            campaign_id="C003",
            ad_copy="Premium footwear collection. Discover your style.",
            impressions=10000,
            clicks=150,
            conversions=8,
            ctr=0.015,
            cvr=0.053,
            cost_per_click=0.50,
            roi=1.1
        ),
        CampaignMetrics(
            campaign_id="C004",
            ad_copy="Free shipping on orders over $50. Shop our best sellers!",
            impressions=10000,
            clicks=520,
            conversions=62,
            ctr=0.052,
            cvr=0.119,
            cost_per_click=0.50,
            roi=4.8
        ),
        CampaignMetrics(
            campaign_id="C005",
            ad_copy="Step into comfort. Engineered for performance.",
            impressions=10000,
            clicks=180,
            conversions=12,
            ctr=0.018,
            cvr=0.067,
            cost_per_click=0.50,
            roi=1.5
        ),
    ]
    
    # Product information
    product_info = ProductInfo(
        name="CloudStep Pro Shoes",
        description="Premium athletic shoes with advanced cushioning technology",
        key_features=[
            "Memory foam insoles",
            "Breathable mesh upper",
            "Lightweight design",
            "Non-slip sole"
        ],
        target_audience="Active adults 25-45 seeking comfort and performance",
        price_range="$79-$129",
        unique_selling_points=[
            "Doctor-recommended arch support",
            "30-day comfort guarantee",
            "Eco-friendly materials"
        ]
    )
    
    # Run optimization
    print("🎯 Running Ad Copy Optimization...\n")
    result = await optimize_ad_copy(
        campaign_data=campaign_data,
        product_info=product_info,
        optimization_goal="conversions"
    )
    
    # Display results
    print("📊 PERFORMANCE INSIGHTS:")
    print(result.performance_insights)
    
    print("\n✅ TOP PERFORMING ELEMENTS:")
    for element in result.top_performing_elements:
        print(f"  • {element}")
    
    print("\n⚠️  AREAS FOR IMPROVEMENT:")
    for area in result.areas_for_improvement:
        print(f"  • {area}")
    
    print("\n🚀 GENERATED AD VARIATIONS:")
    for i, variation in enumerate(result.generated_variations, 1):
        print(f"\n--- Variation {i} ---")
        print(f"Headline: {variation.headline}")
        print(f"Body: {variation.body}")
        print(f"CTA: {variation.call_to_action}")
        print(f"Rationale: {variation.optimization_rationale}")
        print(f"Expected Lift: {variation.estimated_performance_lift}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())