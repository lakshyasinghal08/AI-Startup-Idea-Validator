import React, { useState } from 'react';
import {
  Award,
  BarChart3,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Compass,
  Crosshair,
  DollarSign,
  Flag,
  Megaphone,
  Milestone,
  Rocket,
  ShieldAlert,
  Sparkles,
  Target,
  Users,
} from 'lucide-react';
import Card from '@/components/common/Card';
import { InsightCard } from '@/components/common/WorkspacePatterns';

const HighlightBlock = ({ label, data, icon: Icon, tone = 'neutral' }) => {
  if (!data?.statement) return null;
  return (
    <InsightCard label={label} icon={Icon} tone={tone} footer={data.reasoning || null}>
      <span className="font-medium text-slate-900">{data.statement}</span>
    </InsightCard>
  );
};

/**
 * Progressive-disclosure Go-To-Market Strategy dashboard without nested tablists:
 * Shows Executive GTM, Beachhead/USP, ICP & Pricing upfront, with progressive
 * expanders for detailed channels, First-100 launch steps, and KPI/risk thresholds.
 */
export const GoToMarketSection = ({ gtm }) => {
  const [showChannelsAndPlan, setShowChannelsAndPlan] = useState(true);
  const [showKpisAndRisks, setShowKpisAndRisks] = useState(false);

  if (!gtm) {
    return (
      <Card
        title="Go-To-Market Strategy"
        subtitle="Launch roadmap, pricing, channels & first 100 customers"
        icon={Rocket}
        iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
      >
        <p className="text-sm text-muted">
          Go-To-Market strategy data is not available for this report. Re-run validation to generate
          the full launch playbook.
        </p>
      </Card>
    );
  }

  const icp = gtm.ideal_customer_profile || {};
  const pricing = gtm.pricing_strategy || {};
  const segments = Array.isArray(gtm.customer_segments) ? gtm.customer_segments : [];
  const channels = Array.isArray(gtm.customer_acquisition_channels)
    ? gtm.customer_acquisition_channels
    : [];
  const launchPlan = Array.isArray(gtm.launch_plan) ? gtm.launch_plan : [];
  const first100 = Array.isArray(gtm.first_100_customers_strategy)
    ? gtm.first_100_customers_strategy
    : [];
  const roadmap = Array.isArray(gtm.growth_roadmap) ? gtm.growth_roadmap : [];
  const kpis = Array.isArray(gtm.key_business_kpis) ? gtm.key_business_kpis : [];
  const risks = Array.isArray(gtm.risks_during_launch) ? gtm.risks_during_launch : [];
  const successMetrics = Array.isArray(gtm.success_metrics) ? gtm.success_metrics : [];

  return (
    <section aria-labelledby="gtm-section-heading" className="space-y-6">
      {/* Core Positioning, Beachhead, ICP & Pricing */}
      <Card
        title="Go-To-Market Strategy"
        subtitle="Target buyer wedge, differentiation positioning, and initial pricing architecture"
        icon={Rocket}
        iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
      >
        <div id="gtm-section-heading" className="space-y-5">
          {gtm.executive_gtm_summary?.statement && (
            <InsightCard
              label="Executive GTM Summary"
              icon={Compass}
              tone="primary"
              footer={gtm.executive_gtm_summary.reasoning || null}
            >
              <span className="text-sm sm:text-base font-medium text-slate-900">
                {gtm.executive_gtm_summary.statement}
              </span>
            </InsightCard>
          )}

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <HighlightBlock label="Beachhead Market" data={gtm.beachhead_market} icon={Crosshair} tone="primary" />
            <HighlightBlock label="Positioning" data={gtm.positioning_statement} icon={Target} tone="neutral" />
            <HighlightBlock label="Unique Selling Point" data={gtm.unique_selling_proposition} icon={Sparkles} tone="success" />
          </div>
        </div>
      </Card>

      {/* ICP & Pricing */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card
          title="Ideal Customer Profile (ICP)"
          subtitle="Primary early adopter buyer and key pain triggers"
          icon={Users}
          iconClassName="text-primary bg-primary-soft border-blue-100"
        >
          <div className="space-y-4">
            <div className="bg-slate-50 border border-slate-200/90 rounded-xl p-4 space-y-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="text-sm font-bold text-slate-900">
                  {icp.persona_name || 'Early Adopter Persona'}
                </h3>
                <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-primary-soft text-primary border border-blue-200">
                  Primary ICP
                </span>
              </div>
              {icp.demographics_and_role && (
                <p className="text-xs sm:text-sm text-slate-700 leading-relaxed break-words">
                  {icp.demographics_and_role}
                </p>
              )}
              {Array.isArray(icp.core_pain_points) && icp.core_pain_points.length > 0 && (
                <ul className="text-xs sm:text-sm text-slate-700 list-disc pl-4 space-y-1 pt-1">
                  {icp.core_pain_points.map((pain, idx) => (
                    <li key={idx} className="break-words">{pain}</li>
                  ))}
                </ul>
              )}
            </div>

            {segments.length > 0 && (
              <div className="flex flex-wrap gap-2">
                {segments.map((seg, idx) => (
                  <span
                    key={idx}
                    className="text-xs font-medium px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 border border-slate-200"
                  >
                    {seg.segment} ({seg.priority || 'Primary'})
                  </span>
                ))}
              </div>
            )}
          </div>
        </Card>

        <Card
          title="Pricing Strategy"
          subtitle="Monetization structure and pilot tiers"
          icon={DollarSign}
          iconClassName="text-success bg-success-soft border-success-border"
        >
          <div className="space-y-4">
            <InsightCard
              label="Recommended Model"
              tone="success"
              footer={pricing.reasoning || null}
            >
              <span className="text-base font-bold text-slate-900">
                {pricing.model || 'Tiered SaaS Subscription'}
              </span>
            </InsightCard>

            {Array.isArray(pricing.recommended_tiers) && pricing.recommended_tiers.length > 0 && (
              <ul className="space-y-2">
                {pricing.recommended_tiers.map((tier, idx) => (
                  <li
                    key={idx}
                    className="flex items-start gap-2.5 text-xs sm:text-sm text-slate-800 bg-slate-50 border border-slate-200/80 rounded-lg px-3.5 py-2.5"
                  >
                    <CheckCircle2 className="w-4 h-4 text-success flex-shrink-0 mt-0.5" aria-hidden="true" />
                    <span className="break-words">{tier}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </Card>
      </div>

      {/* Acquisition Channels, Launch Plan & First 100 */}
      {(channels.length > 0 || first100.length > 0 || launchPlan.length > 0) && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2 no-print">
            <h3 className="text-sm font-bold text-slate-900">
              Acquisition Channels, Launch Rollout &amp; First 100 Customers
            </h3>
            <button
              type="button"
              aria-expanded={showChannelsAndPlan}
              onClick={() => setShowChannelsAndPlan((prev) => !prev)}
              className="inline-flex items-center gap-1 text-xs font-semibold text-slate-700 hover:text-slate-900 px-3 py-1.5 rounded-lg bg-muted-soft border border-muted-border transition"
            >
              <span>{showChannelsAndPlan ? 'Collapse Rollout Details' : 'Expand Rollout Details'}</span>
              {showChannelsAndPlan ? (
                <ChevronUp className="w-3.5 h-3.5" aria-hidden="true" />
              ) : (
                <ChevronDown className="w-3.5 h-3.5" aria-hidden="true" />
              )}
            </button>
          </div>

          <div className={showChannelsAndPlan ? 'space-y-6' : 'hidden print:block space-y-6'}>
            {channels.length > 0 && (
              <Card
                title="Customer Acquisition Channels"
                subtitle="Capital-efficient channels tailored to your buyer"
                icon={Megaphone}
                iconClassName="text-warning bg-warning-soft border-warning-border"
              >
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {channels.map((ch, idx) => (
                    <InsightCard
                      key={idx}
                      label={`${ch.channel} • ${ch.expected_cac_profile || 'Low CAC'}`}
                      footer={ch.reasoning || null}
                    >
                      {ch.tactic}
                    </InsightCard>
                  ))}
                </div>
              </Card>
            )}

            {launchPlan.length > 0 && (
              <Card
                title="Launch Phases & Growth Horizon"
                subtitle="Sequenced rollout milestones"
                icon={Milestone}
                iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
              >
                <div className="space-y-4">
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    {launchPlan.map((phase, idx) => (
                      <InsightCard key={idx} label={phase.phase} footer={phase.reasoning || null}>
                        {Array.isArray(phase.objectives) && phase.objectives.length > 0 && (
                          <ul className="list-disc pl-4 space-y-1 text-slate-800">
                            {phase.objectives.map((obj, oIdx) => (
                              <li key={oIdx}>{obj}</li>
                            ))}
                          </ul>
                        )}
                      </InsightCard>
                    ))}
                  </div>
                  {roadmap.length > 0 && (
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2 border-t border-slate-100">
                      {roadmap.map((item, idx) => (
                        <InsightCard key={idx} label={item.timeframe} tone="primary">
                          {item.milestone}
                        </InsightCard>
                      ))}
                    </div>
                  )}
                </div>
              </Card>
            )}

            {first100.length > 0 && (
              <Card
                title="First 100 Customers Playbook"
                subtitle="Step-by-step tactical outreach before scaling paid acquisition"
                icon={Flag}
                iconClassName="text-success bg-success-soft border-success-border"
              >
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {first100.map((step, idx) => (
                    <InsightCard
                      key={idx}
                      label={`${step.step} • ${step.target_channel}`}
                      footer={step.reasoning || null}
                    >
                      {step.execution_tactic}
                    </InsightCard>
                  ))}
                </div>
              </Card>
            )}
          </div>
        </div>
      )}

      {/* KPIs & Launch Risks Accordion */}
      {(kpis.length > 0 || successMetrics.length > 0 || risks.length > 0) && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2 no-print">
            <h3 className="text-sm font-bold text-slate-900">
              Launch KPIs, Success Thresholds &amp; Bottlenecks
            </h3>
            <button
              type="button"
              aria-expanded={showKpisAndRisks}
              onClick={() => setShowKpisAndRisks((prev) => !prev)}
              className="inline-flex items-center gap-1 text-xs font-semibold text-slate-700 hover:text-slate-900 px-3 py-1.5 rounded-lg bg-muted-soft border border-muted-border transition"
            >
              <span>{showKpisAndRisks ? 'Hide KPIs & Launch Risks' : 'Show KPIs & Launch Risks'}</span>
              {showKpisAndRisks ? (
                <ChevronUp className="w-3.5 h-3.5" aria-hidden="true" />
              ) : (
                <ChevronDown className="w-3.5 h-3.5" aria-hidden="true" />
              )}
            </button>
          </div>

          <div className={showKpisAndRisks ? 'grid grid-cols-1 lg:grid-cols-2 gap-6' : 'hidden print:grid grid-cols-1 lg:grid-cols-2 gap-6'}>
            {(kpis.length > 0 || successMetrics.length > 0) && (
              <Card
                title="Key Business KPIs"
                subtitle="Target funnel benchmarks & validation thresholds"
                icon={BarChart3}
                iconClassName="text-primary bg-primary-soft border-blue-100"
              >
                <div className="space-y-3">
                  {kpis.map((item, idx) => (
                    <div key={idx} className="rounded-xl border border-slate-200 bg-slate-50 p-3.5 space-y-1">
                      <p className="text-[11px] font-semibold uppercase tracking-wider text-muted">
                        {item.kpi}
                      </p>
                      <p className="text-sm font-bold text-primary">{item.target}</p>
                      {item.reasoning && <p className="text-xs text-muted">{item.reasoning}</p>}
                    </div>
                  ))}
                  {successMetrics.map((metric, idx) => (
                    <div key={`sm-${idx}`} className="rounded-lg border border-success-border bg-success-soft/50 p-3 space-y-1">
                      <p className="text-xs sm:text-sm font-semibold text-slate-900">
                        <Award className="w-3.5 h-3.5 inline mr-1.5 text-success" aria-hidden="true" />
                        {metric.metric}: <span className="text-success-ink">{metric.threshold}</span>
                      </p>
                    </div>
                  ))}
                </div>
              </Card>
            )}

            {risks.length > 0 && (
              <Card
                title="Launch Risks & Mitigations"
                subtitle="Execution bottlenecks to neutralize pre-launch"
                icon={ShieldAlert}
                iconClassName="text-danger bg-danger-soft border-danger-border"
              >
                <div className="space-y-3">
                  {risks.map((item, idx) => (
                    <InsightCard key={idx} tone="danger" title={item.risk}>
                      <p>
                        <strong className="text-success-ink">Mitigation: </strong>
                        {item.mitigation}
                      </p>
                    </InsightCard>
                  ))}
                </div>
              </Card>
            )}
          </div>
        </div>
      )}
    </section>
  );
};

export default GoToMarketSection;
