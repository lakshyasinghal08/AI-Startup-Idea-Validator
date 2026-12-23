import React, { useState } from 'react';
import {
  Award,
  BarChart3,
  CheckCircle2,
  Compass,
  Crosshair,
  DollarSign,
  Flag,
  Layers,
  Megaphone,
  Milestone,
  Rocket,
  ShieldAlert,
  Sparkles,
  Target,
  TrendingUp,
  Users,
} from 'lucide-react';
import Card from '@/components/common/Card';

const HighlightBlock = ({
  label,
  helper,
  data,
  icon: Icon,
  iconStyle,
  accentStyle = 'bg-slate-50 border-slate-200',
}) => {
  if (!data?.statement) return null;
  return (
    <div className={`rounded-xl border p-4 space-y-2 ${accentStyle}`}>
      <div>
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-slate-700">
          {Icon && <Icon className={`w-4 h-4 flex-shrink-0 ${iconStyle || 'text-blue-600'}`} aria-hidden="true" />}
          <span>{label}</span>
        </div>
        {helper && <p className="text-[11px] text-slate-500 mt-0.5 leading-snug">{helper}</p>}
      </div>
      <p className="text-sm text-slate-900 font-medium leading-relaxed break-words">{data.statement}</p>
      {data.reasoning && (
        <p className="text-xs text-slate-600 leading-relaxed border-t border-slate-200/70 pt-2 break-words">
          <span className="font-semibold text-slate-700">Why this matters: </span>
          {data.reasoning}
        </p>
      )}
    </div>
  );
};

/**
 * Modular Go-To-Market Strategy dashboard section displaying all structured GTM
 * cards with upstream evidence reasoning and responsive grid layouts.
 */
export const GoToMarketSection = ({ gtm }) => {
  const [activeTab, setActiveTab] = useState('core');

  if (!gtm) {
    return (
      <Card
        title="Go-To-Market Strategy"
        subtitle="Launch roadmap, pricing, channels & first 100 customers"
        icon={Rocket}
        iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
      >
        <p className="text-sm text-slate-600">
          Go-To-Market strategy data is not available for this report. Re-run validation to generate the
          full launch playbook.
        </p>
      </Card>
    );
  }

  const icp = gtm.ideal_customer_profile || {};
  const pricing = gtm.pricing_strategy || {};
  const segments = Array.isArray(gtm.customer_segments) ? gtm.customer_segments : [];
  const channels = Array.isArray(gtm.customer_acquisition_channels) ? gtm.customer_acquisition_channels : [];
  const marketing = Array.isArray(gtm.marketing_strategy) ? gtm.marketing_strategy : [];
  const sales = Array.isArray(gtm.sales_strategy) ? gtm.sales_strategy : [];
  const launchPlan = Array.isArray(gtm.launch_plan) ? gtm.launch_plan : [];
  const first100 = Array.isArray(gtm.first_100_customers_strategy) ? gtm.first_100_customers_strategy : [];
  const roadmap = Array.isArray(gtm.growth_roadmap) ? gtm.growth_roadmap : [];
  const kpis = Array.isArray(gtm.key_business_kpis) ? gtm.key_business_kpis : [];
  const risks = Array.isArray(gtm.risks_during_launch) ? gtm.risks_during_launch : [];
  const successMetrics = Array.isArray(gtm.success_metrics) ? gtm.success_metrics : [];

  const showCore = activeTab === 'core' || activeTab === 'all';
  const showLaunch = activeTab === 'launch' || activeTab === 'all';
  const showMetrics = activeTab === 'metrics' || activeTab === 'all';

  return (
    <section aria-labelledby="gtm-section-heading" className="space-y-6">
      {/* Focused Sub-view Switcher */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white border border-slate-200 rounded-xl px-4 py-3 no-print">
        <p className="text-xs text-slate-600">
          Explore your launch plan step by step: <span className="font-semibold text-slate-800">audience & pricing</span>,{' '}
          <span className="font-semibold text-slate-800">acquisition & launch phases</span>, or{' '}
          <span className="font-semibold text-slate-800">KPIs & risks</span>.
        </p>
        <div className="inline-flex flex-wrap gap-1.5" role="tablist" aria-label="Go-To-Market Views">
          {[
            { id: 'core', label: '1. Positioning, ICP & Pricing' },
            { id: 'launch', label: '2. Channels & Launch Plan' },
            { id: 'metrics', label: '3. KPIs & Launch Risks' },
            { id: 'all', label: 'View All' },
          ].map((tab) => (
            <button
              key={tab.id}
              type="button"
              role="tab"
              aria-selected={activeTab === tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition ${
                activeTab === tab.id
                  ? 'bg-indigo-600 text-white shadow-sm'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200/80'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {/* Group 1: Executive Summary, Positioning, ICP & Pricing */}
      <div className={showCore ? 'space-y-6' : 'hidden print:block space-y-6'}>
        <Card
          title="Go-To-Market Strategy"
          subtitle="Clear step-by-step plan for who to target first, how to position the product, and how to price it"
          icon={Rocket}
          iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
        >
          <div id="gtm-section-heading" className="space-y-5">
            {gtm.executive_gtm_summary?.statement && (
              <div className="bg-indigo-50/70 border border-indigo-200/80 rounded-xl p-5 space-y-2.5">
                <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-indigo-800">
                  <Compass className="w-4 h-4 flex-shrink-0" aria-hidden="true" />
                  <span>Executive GTM Summary</span>
                </div>
                <p className="text-sm sm:text-base text-slate-900 font-medium leading-relaxed break-words">
                  {gtm.executive_gtm_summary.statement}
                </p>
                {gtm.executive_gtm_summary.reasoning && (
                  <p className="text-xs sm:text-sm text-indigo-950/80 leading-relaxed pt-1 break-words">
                    <span className="font-semibold">Why this strategy fits: </span>
                    {gtm.executive_gtm_summary.reasoning}
                  </p>
                )}
              </div>
            )}

            {/* Beachhead, Positioning, USP */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <HighlightBlock
                label="Beachhead Market"
                helper="The smallest, highest-urgency customer niche to win first before expanding."
                data={gtm.beachhead_market}
                icon={Crosshair}
                iconStyle="text-blue-600"
                accentStyle="bg-blue-50/50 border-blue-200/80"
              />
              <HighlightBlock
                label="Positioning Statement"
                helper="How your startup stands apart from alternatives in the buyer's mind."
                data={gtm.positioning_statement}
                icon={Target}
                iconStyle="text-indigo-600"
                accentStyle="bg-slate-50 border-slate-200"
              />
              <HighlightBlock
                label="Unique Selling Proposition (USP)"
                helper="The clearest #1 benefit that makes customers pick you over incumbents."
                data={gtm.unique_selling_proposition}
                icon={Sparkles}
                iconStyle="text-emerald-600"
                accentStyle="bg-emerald-50/50 border-emerald-200/80"
              />
            </div>
          </div>
        </Card>

        {/* Target Customer (ICP + Segments) & Pricing Strategy */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card
            title="Ideal Customer Profile (ICP) & Segments"
            subtitle="The exact first buyer persona who feels the pain most acutely and buys fastest"
            icon={Users}
            iconClassName="text-blue-600 bg-blue-50 border-blue-100"
          >
          <div className="space-y-4">
            <div className="bg-slate-50 border border-slate-200/90 rounded-xl p-4 space-y-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h4 className="text-sm font-bold text-slate-900">
                  {icp.persona_name || 'Early Adopter Persona'}
                </h4>
                <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200">
                  Primary ICP
                </span>
              </div>
              {icp.demographics_and_role && (
                <p className="text-xs sm:text-sm text-slate-700 leading-relaxed break-words">
                  {icp.demographics_and_role}
                </p>
              )}

              {Array.isArray(icp.core_pain_points) && icp.core_pain_points.length > 0 && (
                <div className="pt-1">
                  <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1">
                    Core Pain Points
                  </p>
                  <ul className="text-xs sm:text-sm text-slate-700 list-disc pl-4 space-y-1">
                    {icp.core_pain_points.map((pain, idx) => (
                      <li key={idx} className="break-words">{pain}</li>
                    ))}
                  </ul>
                </div>
              )}

              {Array.isArray(icp.buying_triggers) && icp.buying_triggers.length > 0 && (
                <div className="pt-1">
                  <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1">
                    Buying Triggers
                  </p>
                  <ul className="text-xs sm:text-sm text-slate-700 list-disc pl-4 space-y-1">
                    {icp.buying_triggers.map((trigger, idx) => (
                      <li key={idx} className="break-words">{trigger}</li>
                    ))}
                  </ul>
                </div>
              )}

              {icp.reasoning && (
                <p className="text-xs text-slate-600 pt-2 border-t border-slate-200/80 break-words">
                  <span className="font-semibold text-slate-700">Why this ICP: </span>
                  {icp.reasoning}
                </p>
              )}
            </div>

            {segments.length > 0 && (
              <div className="space-y-2.5">
                <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Target Customer Segments
                </p>
                <div className="space-y-2">
                  {segments.map((seg, idx) => (
                    <div
                      key={idx}
                      className="rounded-lg border border-slate-200/80 bg-white px-3.5 py-2.5 space-y-1"
                    >
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="text-xs sm:text-sm font-semibold text-slate-900 break-words">
                          {seg.segment}
                        </span>
                        <span className="text-[11px] font-medium px-2 py-0.5 rounded-full bg-slate-100 text-slate-700 border border-slate-200">
                          {seg.priority || 'Primary'}
                        </span>
                      </div>
                      {seg.reasoning && (
                        <p className="text-xs text-slate-600 leading-relaxed break-words">{seg.reasoning}</p>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </Card>

        <Card
          title="Pricing Strategy"
          subtitle="Monetization architecture benchmarked against incumbents"
          icon={DollarSign}
          iconClassName="text-emerald-600 bg-emerald-50 border-emerald-100"
        >
          <div className="space-y-4">
            <div className="bg-emerald-50/60 border border-emerald-200/80 rounded-xl p-4 space-y-2">
              <p className="text-[11px] font-bold uppercase tracking-wider text-emerald-800">
                Recommended Model
              </p>
              <p className="text-base font-bold text-slate-900 break-words">
                {pricing.model || 'Freemium + Tiered SaaS'}
              </p>
              {pricing.reasoning && (
                <p className="text-xs sm:text-sm text-slate-700 leading-relaxed pt-1 break-words">
                  {pricing.reasoning}
                </p>
              )}
            </div>

            {Array.isArray(pricing.recommended_tiers) && pricing.recommended_tiers.length > 0 && (
              <div className="space-y-2">
                <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Suggested Early-Stage Tiers
                </p>
                <ul className="space-y-2">
                  {pricing.recommended_tiers.map((tier, idx) => (
                    <li
                      key={idx}
                      className="flex items-start gap-2.5 text-xs sm:text-sm text-slate-800 bg-slate-50 border border-slate-200/80 rounded-lg px-3.5 py-2.5"
                    >
                      <CheckCircle2 className="w-4 h-4 text-emerald-600 flex-shrink-0 mt-0.5" aria-hidden="true" />
                      <span className="break-words">{tier}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </Card>
      </div>
      </div>

      {/* Group 2: Customer Acquisition Channels, Marketing/Sales, Launch & First 100 */}
      <div className={showLaunch ? 'space-y-6' : 'hidden print:block space-y-6'}>
      {channels.length > 0 && (
        <Card
          title="Customer Acquisition Channels"
          subtitle="Low-CAC organic, community, and founder-led distribution tactics"
          icon={Megaphone}
          iconClassName="text-amber-600 bg-amber-50 border-amber-100"
        >
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {channels.map((ch, idx) => (
              <div
                key={idx}
                className="rounded-xl border border-slate-200/90 bg-slate-50/70 p-4 space-y-2 flex flex-col justify-between"
              >
                <div className="space-y-2">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h4 className="text-sm font-bold text-slate-900 break-words">{ch.channel}</h4>
                    <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200">
                      {ch.expected_cac_profile || 'Low CAC'}
                    </span>
                  </div>
                  <p className="text-xs sm:text-sm text-slate-800 leading-relaxed break-words">{ch.tactic}</p>
                </div>
                {ch.reasoning && (
                  <p className="text-xs text-slate-600 leading-relaxed border-t border-slate-200/80 pt-2 break-words">
                    <span className="font-semibold text-slate-700">Why it fits: </span>
                    {ch.reasoning}
                  </p>
                )}
              </div>
            ))}
          </div>
        </Card>
      )}

      {/* 4. Marketing Strategy & Sales Strategy */}
      {(marketing.length > 0 || sales.length > 0) && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Card
            title="Marketing Strategy"
            subtitle="Messaging, content & community growth pillars"
            icon={Layers}
            iconClassName="text-blue-600 bg-blue-50 border-blue-100"
          >
            <div className="space-y-3">
              {marketing.map((item, idx) => (
                <div key={idx} className="rounded-xl border border-slate-200/80 bg-slate-50/70 p-4 space-y-1.5">
                  <h4 className="text-sm font-semibold text-slate-900 break-words">{item.pillar}</h4>
                  <p className="text-xs sm:text-sm text-slate-700 leading-relaxed break-words">{item.description}</p>
                  {item.reasoning && (
                    <p className="text-xs text-slate-500 pt-1 break-words">
                      <span className="font-medium text-slate-700">Rationale: </span>
                      {item.reasoning}
                    </p>
                  )}
                </div>
              ))}
            </div>
          </Card>

          <Card
            title="Sales Strategy"
            subtitle="Conversion motion from pilot onboarding to recurring revenue"
            icon={TrendingUp}
            iconClassName="text-teal-600 bg-teal-50 border-teal-100"
          >
            <div className="space-y-3">
              {sales.map((item, idx) => (
                <div key={idx} className="rounded-xl border border-slate-200/80 bg-slate-50/70 p-4 space-y-1.5">
                  <h4 className="text-sm font-semibold text-slate-900 break-words">{item.pillar}</h4>
                  <p className="text-xs sm:text-sm text-slate-700 leading-relaxed break-words">{item.description}</p>
                  {item.reasoning && (
                    <p className="text-xs text-slate-500 pt-1 break-words">
                      <span className="font-medium text-slate-700">Rationale: </span>
                      {item.reasoning}
                    </p>
                  )}
                </div>
              ))}
            </div>
          </Card>
        </div>
      )}

      {/* 5. Launch Roadmap & Growth Milestones */}
      {(launchPlan.length > 0 || roadmap.length > 0) && (
        <Card
          title="Launch Roadmap & Growth Phases"
          subtitle="Sequenced pre-launch, private beta, public rollout & scaling milestones"
          icon={Milestone}
          iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
        >
          <div className="space-y-5">
            {launchPlan.length > 0 && (
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {launchPlan.map((phase, idx) => (
                  <div
                    key={idx}
                    className="rounded-xl border border-slate-200/90 bg-slate-50/80 p-4 space-y-3 flex flex-col justify-between"
                  >
                    <div className="space-y-2.5">
                      <span className="inline-block text-[11px] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
                        {phase.phase}
                      </span>
                      {Array.isArray(phase.objectives) && phase.objectives.length > 0 && (
                        <div>
                          <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1">
                            Objectives
                          </p>
                          <ul className="text-xs sm:text-sm text-slate-800 list-disc pl-4 space-y-1">
                            {phase.objectives.map((obj, oIdx) => (
                              <li key={oIdx} className="break-words">{obj}</li>
                            ))}
                          </ul>
                        </div>
                      )}
                      {Array.isArray(phase.actions) && phase.actions.length > 0 && (
                        <div>
                          <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-1">
                            Key Actions
                          </p>
                          <ul className="text-xs text-slate-700 list-disc pl-4 space-y-1">
                            {phase.actions.map((act, aIdx) => (
                              <li key={aIdx} className="break-words">{act}</li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                    {phase.reasoning && (
                      <p className="text-xs text-slate-600 border-t border-slate-200/80 pt-2 break-words">
                        <span className="font-semibold text-slate-700">Why: </span>
                        {phase.reasoning}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            )}

            {roadmap.length > 0 && (
              <div className="space-y-2.5 pt-2 border-t border-slate-100">
                <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                  Post-Launch Growth Horizon
                </p>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {roadmap.map((item, idx) => (
                    <div key={idx} className="rounded-xl border border-slate-200/80 bg-white p-4 space-y-1.5">
                      <p className="text-xs font-bold text-blue-700 uppercase tracking-wider">
                        {item.timeframe}
                      </p>
                      <p className="text-sm font-semibold text-slate-900 break-words">{item.milestone}</p>
                      {item.reasoning && (
                        <p className="text-xs text-slate-600 leading-relaxed break-words">{item.reasoning}</p>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </Card>
      )}

      {/* 6. First 100 Customers Playbook */}
      {first100.length > 0 && (
        <Card
          title="First 100 Customers Strategy"
          subtitle="Step-by-step tactical playbook for initial customer acquisition without paid bloat"
          icon={Flag}
          iconClassName="text-emerald-600 bg-emerald-50 border-emerald-100"
        >
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {first100.map((step, idx) => (
              <div
                key={idx}
                className="rounded-xl border border-slate-200/90 bg-slate-50/70 p-4 space-y-2"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-xs font-bold text-emerald-700 uppercase tracking-wider">
                    {step.step}
                  </span>
                  <span className="text-[11px] font-medium px-2.5 py-0.5 rounded-full bg-white text-slate-700 border border-slate-200">
                    {step.target_channel}
                  </span>
                </div>
                <p className="text-xs sm:text-sm text-slate-900 leading-relaxed break-words">
                  {step.execution_tactic}
                </p>
                {step.reasoning && (
                  <p className="text-xs text-slate-600 leading-relaxed border-t border-slate-200/80 pt-2 break-words">
                    <span className="font-semibold text-slate-700">Why it works: </span>
                    {step.reasoning}
                  </p>
                )}
              </div>
            ))}
          </div>
        </Card>
      )}
      </div>

      {/* Group 3: KPIs, Success Metrics & Launch Risks */}
      <div className={showMetrics ? 'space-y-6' : 'hidden print:block space-y-6'}>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {(kpis.length > 0 || successMetrics.length > 0) && (
          <Card
            title="Key Business KPIs & Success Metrics"
            subtitle="Quantitative funnel targets & launch go/no-go thresholds"
            icon={BarChart3}
            iconClassName="text-blue-600 bg-blue-50 border-blue-100"
          >
            <div className="space-y-4">
              {kpis.length > 0 && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {kpis.map((item, idx) => (
                    <div key={idx} className="rounded-xl border border-slate-200/80 bg-slate-50 p-3.5 space-y-1">
                      <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 break-words">
                        {item.kpi}
                      </p>
                      <p className="text-sm font-bold text-blue-700 break-words">{item.target}</p>
                      {item.reasoning && (
                        <p className="text-xs text-slate-600 leading-relaxed break-words">{item.reasoning}</p>
                      )}
                    </div>
                  ))}
                </div>
              )}

              {successMetrics.length > 0 && (
                <div className="space-y-2 pt-2 border-t border-slate-100">
                  <div className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-emerald-700">
                    <Award className="w-3.5 h-3.5" aria-hidden="true" />
                    <span>Launch Validation Thresholds</span>
                  </div>
                  {successMetrics.map((metric, idx) => (
                    <div key={idx} className="rounded-lg border border-emerald-200/80 bg-emerald-50/50 p-3 space-y-1">
                      <p className="text-xs sm:text-sm font-semibold text-slate-900 break-words">
                        {metric.metric}: <span className="text-emerald-800">{metric.threshold}</span>
                      </p>
                      {metric.reasoning && (
                        <p className="text-xs text-slate-600 leading-relaxed break-words">{metric.reasoning}</p>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </Card>
        )}

        {risks.length > 0 && (
          <Card
            title="Launch Risks & Mitigations"
            subtitle="Go-To-Market execution bottlenecks and preventative actions"
            icon={ShieldAlert}
            iconClassName="text-rose-600 bg-rose-50 border-rose-100"
          >
            <div className="space-y-3">
              {risks.map((item, idx) => (
                <div key={idx} className="rounded-xl border border-rose-200/70 bg-rose-50/40 p-4 space-y-1.5">
                  <p className="text-sm font-semibold text-rose-950 break-words">{item.risk}</p>
                  <p className="text-xs sm:text-sm text-slate-800 leading-relaxed break-words">
                    <span className="font-semibold text-emerald-800">Mitigation: </span>
                    {item.mitigation}
                  </p>
                  {item.reasoning && (
                    <p className="text-xs text-slate-600 leading-relaxed break-words">{item.reasoning}</p>
                  )}
                </div>
              ))}
            </div>
          </Card>
        )}
      </div>
      </div>
    </section>
  );
};

export default GoToMarketSection;
