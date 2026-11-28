type FeatureIconName = "automation" | "audit" | "access" | "alerts";

function FeatureIcon({ name }: { name: FeatureIconName }) {
  return (
    <svg
      viewBox="0 0 24 24"
      className="h-5 w-5"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.7}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {name === "automation" && <path d="M13 2 4.5 13H11l-1 9 8.5-11H12l1-9Z" />}
      {name === "audit" && (
        <>
          <path d="M12 3 4.5 6v5c0 4.5 3.2 8.7 7.5 10 4.3-1.3 7.5-5.5 7.5-10V6L12 3Z" />
          <path d="m9 12 2 2 4-4" />
        </>
      )}
      {name === "access" && (
        <>
          <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" />
          <circle cx="9" cy="7" r="4" />
          <path d="M22 21v-2a4 4 0 0 0-3-3.87" />
          <path d="M16 3.13a4 4 0 0 1 0 7.75" />
        </>
      )}
      {name === "alerts" && (
        <>
          <path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9" />
          <path d="M13.73 21a2 2 0 0 1-3.46 0" />
        </>
      )}
    </svg>
  );
}

const features: Array<{
  icon: FeatureIconName;
  title: string;
  description: string;
}> = [
  {
    icon: "automation",
    title: "Workspace Automation",
    description:
      "Automate routing, follow-ups, and repetitive team workflows so your people can focus on the work that matters.",
  },
  {
    icon: "audit",
    title: "Encrypted Audit Logs",
    description:
      "Every action is captured in tamper-evident, encrypted logs, giving you complete operational visibility without exposing sensitive data.",
  },
  {
    icon: "access",
    title: "Role-Based Access",
    description:
      "Granular permissions keep customer records, billing details, and workspace settings available only to the right people.",
  },
  {
    icon: "alerts",
    title: "Real-Time Alerts",
    description:
      "Instant notifications surface critical incidents, SLA risks, and customer escalations before they become bigger problems.",
  },
];

const plans: Array<{
  name: string;
  price: string;
  cadence: string;
  description: string;
  features: string[];
  cta: string;
  highlighted?: boolean;
}> = [
  {
    name: "Starter",
    price: "$29",
    cadence: "/mo",
    description: "A dependable foundation for small teams building a support rhythm.",
    features: ["Up to 5 seats", "Email support", "14-day free trial", "Core workspace automation"],
    cta: "Start free trial",
  },
  {
    name: "Pro",
    price: "$99",
    cadence: "/mo",
    description: "More automation and assurance for growing teams with higher stakes.",
    features: ["Up to 25 seats", "Priority chat support", "SSO", "99.9% SLA", "Encrypted audit logs"],
    cta: "Choose Pro",
    highlighted: true,
  },
  {
    name: "Enterprise",
    price: "Custom",
    cadence: "pricing",
    description: "A tailored operating layer for large teams with complex requirements.",
    features: [
      "Unlimited seats",
      "Dedicated Google Chat/Slack escalation",
      "Custom retention",
      "Role-based access",
    ],
    cta: "Talk to sales",
  },
];

const securityItems = [
  {
    title: "Field-level encryption",
    detail: "AES-128-CBC / Fernet field encryption at rest protects sensitive workspace and customer data.",
  },
  {
    title: "SOC 2 Type II alignment",
    detail: "Security controls and processes are aligned with SOC 2 Type II expectations.",
  },
  {
    title: "GDPR-ready data export",
    detail: "Request a complete workspace data export and receive it within 48 hours.",
  },
  {
    title: "Direct security contact",
    detail: "Reach our security team at security@northstar.example for reviews and incident questions.",
  },
];

const faqs = [
  {
    question: "How does the free trial work?",
    answer:
      "Start a 14-day free trial with no card required. Explore automation, alerts, audit logs, and the full support workspace before choosing a plan.",
  },
  {
    question: "What is the refund policy?",
    answer:
      "If Northstar Workspace is not the right fit, request a full refund within 30 days by emailing billing@northstar.example.",
  },
  {
    question: "When is support available?",
    answer:
      "Our team is available Monday–Friday, 8:00 AM–6:00 PM EST. Critical outages are covered by a 24/7 critical outage line.",
  },
  {
    question: "Can we use our existing identity provider?",
    answer:
      "Yes. SSO is included on the Pro plan, and Enterprise teams can pair it with custom retention and role-based access controls.",
  },
];

export function LandingPage() {
  return (
    <div className="relative min-h-screen overflow-hidden bg-[#0b0d12] text-zinc-100">
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-x-0 top-0 h-[720px] bg-[radial-gradient(circle_at_50%_0%,rgba(139,92,246,0.18),transparent_62%)]"
      />
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -left-40 top-[520px] h-96 w-96 rounded-full bg-violet-600/10 blur-3xl"
      />
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -right-40 top-[960px] h-96 w-96 rounded-full bg-cyan-500/10 blur-3xl"
      />

      <header className="sticky top-0 z-40 border-b border-white/5 bg-[#0b0d12]/80 backdrop-blur-xl">
        <nav className="mx-auto flex h-16 w-full max-w-6xl items-center justify-between px-6" aria-label="Primary navigation">
          <a href="#top" className="flex items-center gap-2.5" aria-label="Northstar Workspace home">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-violet-600 text-sm font-bold text-white shadow-lg shadow-violet-950/50">
              N
            </span>
            <span className="text-sm font-semibold tracking-tight text-white">Northstar Workspace</span>
          </a>
          <div className="hidden items-center gap-7 text-sm text-zinc-400 md:flex">
            <a className="transition hover:text-white" href="#features">Features</a>
            <a className="transition hover:text-white" href="#pricing">Pricing</a>
            <a className="transition hover:text-white" href="#security">Security</a>
            <a className="transition hover:text-white" href="#faq">FAQ</a>
          </div>
          <a
            href="#pricing"
            className="rounded-full border border-violet-400/30 bg-violet-500/10 px-4 py-2 text-sm font-medium text-violet-200 transition hover:border-violet-300/60 hover:bg-violet-500/20 hover:text-white"
          >
            Start free trial
          </a>
        </nav>
      </header>

      <div id="top" className="relative mx-auto w-full max-w-6xl px-6">
        <section className="grid items-center gap-14 pb-24 pt-20 lg:grid-cols-[1.05fr_0.95fr] lg:pb-32 lg:pt-28" aria-labelledby="hero-heading">
          <div>
            <p className="mb-5 inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.04] px-3 py-1 text-xs font-medium text-zinc-300">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
              Built for modern operations teams
            </p>
            <h1 id="hero-heading" className="max-w-2xl text-5xl font-semibold leading-[1.05] tracking-[-0.04em] text-white sm:text-6xl lg:text-7xl">
              Northstar Workspace
            </h1>
            <p className="mt-6 max-w-xl text-lg leading-8 text-zinc-400">
              The AI-powered team operations &amp; customer support platform that brings automation, encrypted audit trails, access control, and real-time alerts into one calm workspace.
            </p>
            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <a
                href="#pricing"
                className="inline-flex items-center justify-center rounded-full bg-violet-600 px-6 py-3 text-sm font-semibold text-white shadow-lg shadow-violet-950/50 transition hover:bg-violet-500"
              >
                Start your 14-day free trial
              </a>
              <a
                href="#features"
                className="inline-flex items-center justify-center rounded-full border border-white/10 bg-white/[0.03] px-6 py-3 text-sm font-semibold text-zinc-200 transition hover:border-white/20 hover:bg-white/[0.06]"
              >
                Explore the platform
              </a>
            </div>
            <p className="mt-4 text-xs text-zinc-500">14-day free trial · No card required · Cancel anytime</p>
            <dl className="mt-10 grid max-w-lg grid-cols-3 gap-4 border-t border-white/5 pt-6">
              <div>
                <dt className="text-xs uppercase tracking-[0.16em] text-zinc-500">Availability</dt>
                <dd className="mt-1 text-lg font-semibold text-white">99.9% SLA</dd>
              </div>
              <div>
                <dt className="text-xs uppercase tracking-[0.16em] text-zinc-500">Data export</dt>
                <dd className="mt-1 text-lg font-semibold text-white">Within 48h</dd>
              </div>
              <div>
                <dt className="text-xs uppercase tracking-[0.16em] text-zinc-500">Support</dt>
                <dd className="mt-1 text-lg font-semibold text-white">24/7 outages</dd>
              </div>
            </dl>
          </div>

          <div className="relative">
            <div className="absolute -inset-6 rounded-[2rem] bg-violet-600/10 blur-3xl" aria-hidden="true" />
            <div className="relative rounded-3xl border border-white/10 bg-zinc-900/70 p-5 shadow-2xl shadow-black/40 backdrop-blur">
              <div className="flex items-center justify-between border-b border-white/5 pb-4">
                <div>
                  <p className="text-xs uppercase tracking-[0.18em] text-zinc-500">Operations overview</p>
                  <p className="mt-1 text-sm font-medium text-zinc-200">Live workspace health</p>
                </div>
                <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-400/20 bg-emerald-400/10 px-2.5 py-1 text-[11px] font-medium text-emerald-300">
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
                  All systems normal
                </span>
              </div>

              <div className="mt-5 grid grid-cols-2 gap-3">
                <div className="rounded-2xl border border-white/5 bg-white/[0.03] p-4">
                  <p className="text-xs text-zinc-500">Automated this week</p>
                  <p className="mt-2 text-3xl font-semibold tracking-tight text-white">1,284</p>
                  <p className="mt-1 text-[11px] text-emerald-400">+18% vs last week</p>
                </div>
                <div className="rounded-2xl border border-white/5 bg-white/[0.03] p-4">
                  <p className="text-xs text-zinc-500">Open escalations</p>
                  <p className="mt-2 text-3xl font-semibold tracking-tight text-white">07</p>
                  <p className="mt-1 text-[11px] text-zinc-500">2 priority · 5 standard</p>
                </div>
              </div>

              <div className="mt-3 rounded-2xl border border-white/5 bg-white/[0.03] p-4">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-zinc-400">Response target compliance</span>
                  <span className="font-medium text-violet-300">98.6%</span>
                </div>
                <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-zinc-800">
                  <div className="h-full w-[98.6%] rounded-full bg-gradient-to-r from-violet-500 to-cyan-400" />
                </div>
                <div className="mt-3 flex items-center justify-between text-[11px] text-zinc-500">
                  <span>Priority 1 · 30 min</span>
                  <span>Priority 2 · 4 hrs</span>
                </div>
              </div>

              <div className="mt-3 space-y-2">
                {[
                  ["Billing access reviewed", "Role-based access · just now"],
                  ["Outage alert resolved", "Real-time alerts · 4 min ago"],
                  ["Audit log exported", "Encrypted logs · 12 min ago"],
                ].map(([title, meta]) => (
                  <div key={title} className="flex items-center gap-3 rounded-xl border border-white/5 bg-white/[0.02] px-3 py-2.5">
                    <span className="h-1.5 w-1.5 shrink-0 rounded-full bg-violet-400" />
                    <div className="min-w-0">
                      <p className="truncate text-xs font-medium text-zinc-300">{title}</p>
                      <p className="truncate text-[11px] text-zinc-600">{meta}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>

        <section id="features" className="scroll-mt-24 border-t border-white/5 py-24" aria-labelledby="features-heading">
          <div className="max-w-2xl">
            <p className="text-xs font-semibold uppercase tracking-[0.2em] text-violet-400">One workspace, less busywork</p>
            <h2 id="features-heading" className="mt-3 text-3xl font-semibold tracking-[-0.03em] text-white sm:text-4xl">
              The operating layer for modern teams
            </h2>
            <p className="mt-4 text-base leading-7 text-zinc-400">
              Northstar connects the everyday signals your team already handles, then turns them into fast, accountable action.
            </p>
          </div>
          <div className="mt-12 grid gap-4 sm:grid-cols-2">
            {features.map((feature) => (
              <article
                key={feature.title}
                className="group rounded-2xl border border-white/5 bg-white/[0.025] p-6 transition hover:border-violet-400/20 hover:bg-white/[0.04]"
              >
                <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-violet-400/20 bg-violet-500/10 text-violet-300">
                  <FeatureIcon name={feature.icon} />
                </div>
                <h3 className="mt-5 text-base font-semibold text-white">{feature.title}</h3>
                <p className="mt-2 text-sm leading-6 text-zinc-400">{feature.description}</p>
              </article>
            ))}
          </div>
        </section>

        <section id="pricing" className="scroll-mt-24 border-t border-white/5 py-24" aria-labelledby="pricing-heading">
          <div className="flex flex-col gap-5 md:flex-row md:items-end md:justify-between">
            <div className="max-w-2xl">
              <p className="text-xs font-semibold uppercase tracking-[0.2em] text-violet-400">Simple, transparent pricing</p>
              <h2 id="pricing-heading" className="mt-3 text-3xl font-semibold tracking-[-0.03em] text-white sm:text-4xl">
                Start small. Scale with confidence.
              </h2>
              <p className="mt-4 text-base leading-7 text-zinc-400">
                Every plan includes the core workspace, encrypted audit logs, and a 14-day free trial with no card required.
              </p>
            </div>
            <p className="text-sm text-zinc-500">Prices in USD. Cancel anytime.</p>
          </div>

          <div className="mt-12 grid gap-5 lg:grid-cols-3">
            {plans.map((plan) => (
              <article
                key={plan.name}
                className={`relative flex flex-col rounded-3xl border p-6 ${
                  plan.highlighted
                    ? "border-violet-400/40 bg-violet-500/[0.08] shadow-2xl shadow-violet-950/30"
                    : "border-white/10 bg-white/[0.025]"
                }`}
              >
                {plan.highlighted && (
                  <span className="absolute -top-3 left-6 rounded-full border border-violet-300/30 bg-violet-500 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.14em] text-white">
                    Most popular
                  </span>
                )}
                <h3 className="text-lg font-semibold text-white">{plan.name}</h3>
                <p className="mt-2 min-h-[2.5rem] text-sm leading-6 text-zinc-400">{plan.description}</p>
                <div className="mt-6 flex items-end gap-1">
                  <span className="text-4xl font-semibold tracking-[-0.04em] text-white">{plan.price}</span>
                  <span className="pb-1 text-sm text-zinc-500">{plan.cadence}</span>
                </div>
                <ul className="mt-6 flex-1 space-y-3 border-t border-white/5 pt-6">
                  {plan.features.map((feature) => (
                    <li key={feature} className="flex items-start gap-2.5 text-sm text-zinc-300">
                      <svg viewBox="0 0 24 24" className="mt-0.5 h-4 w-4 shrink-0 text-violet-400" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                        <path d="m5 12 4 4L19 6" />
                      </svg>
                      <span>{feature}</span>
                    </li>
                  ))}
                </ul>
                <a
                  href="#faq"
                  className={`mt-7 inline-flex items-center justify-center rounded-full px-5 py-3 text-sm font-semibold transition ${
                    plan.highlighted
                      ? "bg-violet-600 text-white hover:bg-violet-500"
                      : "border border-white/10 bg-white/[0.03] text-zinc-200 hover:border-white/20 hover:bg-white/[0.06]"
                  }`}
                >
                  {plan.cta}
                </a>
              </article>
            ))}
          </div>
        </section>

        <section id="security" className="scroll-mt-24 border-t border-white/5 py-24" aria-labelledby="security-heading">
          <div className="grid gap-12 lg:grid-cols-[0.9fr_1.1fr] lg:items-start">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.2em] text-violet-400">Security &amp; compliance</p>
              <h2 id="security-heading" className="mt-3 text-3xl font-semibold tracking-[-0.03em] text-white sm:text-4xl">
                Built for teams that handle sensitive work
              </h2>
              <p className="mt-4 max-w-lg text-base leading-7 text-zinc-400">
                Northstar treats security as part of the product, not a settings page. Encryption, auditability, and access control are designed into the workspace from day one.
              </p>
              <a
                href="mailto:security@northstar.example"
                className="mt-6 inline-flex items-center gap-2 text-sm font-medium text-violet-300 transition hover:text-violet-200"
              >
                security@northstar.example
                <span aria-hidden="true">→</span>
              </a>
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              {securityItems.map((item) => (
                <article key={item.title} className="rounded-2xl border border-white/5 bg-white/[0.025] p-5">
                  <div className="flex items-center gap-2.5">
                    <span className="flex h-7 w-7 items-center justify-center rounded-lg border border-emerald-400/20 bg-emerald-400/10 text-emerald-300">
                      <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                        <path d="m5 12 4 4L19 6" />
                      </svg>
                    </span>
                    <h3 className="text-sm font-semibold text-white">{item.title}</h3>
                  </div>
                  <p className="mt-3 text-sm leading-6 text-zinc-400">{item.detail}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section id="faq" className="scroll-mt-24 border-t border-white/5 py-24" aria-labelledby="faq-heading">
          <div className="grid gap-12 lg:grid-cols-[0.85fr_1.15fr] lg:items-start">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.2em] text-violet-400">Onboarding &amp; FAQ</p>
              <h2 id="faq-heading" className="mt-3 text-3xl font-semibold tracking-[-0.03em] text-white sm:text-4xl">
                Get productive on day one
              </h2>
              <p className="mt-4 text-base leading-7 text-zinc-400">
                Start a 14-day free trial with no card required. Our team helps you connect the workspace, invite your people, and set a support rhythm that lasts.
              </p>
              <div className="mt-8 rounded-2xl border border-white/5 bg-white/[0.025] p-5">
                <p className="text-xs font-semibold uppercase tracking-[0.16em] text-zinc-500">Support hours</p>
                <p className="mt-2 text-sm text-zinc-300">Monday–Friday, 8:00 AM–6:00 PM EST</p>
                <p className="mt-1 text-sm text-zinc-500">24/7 critical outage line</p>
                <a href="mailto:billing@northstar.example" className="mt-4 inline-flex text-sm font-medium text-violet-300 transition hover:text-violet-200">
                  billing@northstar.example
                </a>
              </div>
            </div>
            <div className="divide-y divide-white/5 rounded-3xl border border-white/5 bg-white/[0.02] px-6">
              {faqs.map((faq) => (
                <article key={faq.question} className="py-6">
                  <h3 className="text-sm font-semibold text-white">{faq.question}</h3>
                  <p className="mt-2 text-sm leading-6 text-zinc-400">{faq.answer}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section className="border-t border-white/5 py-20" aria-labelledby="cta-heading">
          <div className="relative overflow-hidden rounded-3xl border border-violet-400/20 bg-gradient-to-br from-violet-600/10 via-zinc-900 to-cyan-500/10 px-6 py-12 text-center sm:px-12">
            <div aria-hidden="true" className="pointer-events-none absolute left-1/2 top-0 h-40 w-96 -translate-x-1/2 rounded-full bg-violet-500/20 blur-3xl" />
            <h2 id="cta-heading" className="relative text-3xl font-semibold tracking-[-0.03em] text-white sm:text-4xl">
              Bring your operations into focus
            </h2>
            <p className="relative mx-auto mt-4 max-w-xl text-base leading-7 text-zinc-400">
              Give your team one calm place to automate work, protect customer data, and respond before issues escalate.
            </p>
            <div className="relative mt-8 flex flex-col justify-center gap-3 sm:flex-row">
              <a href="#pricing" className="inline-flex items-center justify-center rounded-full bg-violet-600 px-6 py-3 text-sm font-semibold text-white shadow-lg shadow-violet-950/50 transition hover:bg-violet-500">
                Start your 14-day free trial
              </a>
              <a href="mailto:security@northstar.example" className="inline-flex items-center justify-center rounded-full border border-white/10 bg-white/[0.03] px-6 py-3 text-sm font-semibold text-zinc-200 transition hover:border-white/20 hover:bg-white/[0.06]">
                Talk to our team
              </a>
            </div>
            <p className="relative mt-4 text-xs text-zinc-500">No card required · Full refund within 30 days</p>
          </div>
        </section>
      </div>

      <footer className="relative border-t border-white/5">
        <div className="mx-auto flex w-full max-w-6xl flex-col gap-4 px-6 py-8 text-xs text-zinc-500 sm:flex-row sm:items-center sm:justify-between">
          <p>&copy; 2026 Northstar Workspace. AI-powered team operations &amp; customer support.</p>
          <div className="flex flex-wrap gap-5">
            <a className="transition hover:text-zinc-300" href="#features">Features</a>
            <a className="transition hover:text-zinc-300" href="#pricing">Pricing</a>
            <a className="transition hover:text-zinc-300" href="#security">Security</a>
            <a className="transition hover:text-zinc-300" href="mailto:security@northstar.example">Contact</a>
          </div>
        </div>
      </footer>
    </div>
  );
}
