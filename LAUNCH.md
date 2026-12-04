# Cyber Connect publication preparation

Cyber Connect is a Station project. This repository currently runs a local B2B preview. Confirm the operating entity and the markets it will serve before applying jurisdiction-specific requirements. A B2B form can still collect personal information, including a named work email.

## First paid engagements

Start with software and service suppliers facing a customer security review. Handle the first three paid projects manually and use the same review process for providers who apply through the site, LinkedIn, or a referral.

Before quoting, decide whether Station is the contracting provider or the buyer contracts directly with the specialist. Test a disclosed fixed buyer fee for scoping and comparison. State whether delivery review is included, who performs it, and how to address missing deliverables. Keep benchmark pricing, ratings, escrow, and agent listings as future work until the operating process supports them.

1. **Review the provider for the brief.** Record who would lead the work, their role on a comparable project, and their availability for the buyer’s deadline. When relevant, check a credential, reference, or redacted work sample. Record what you verified and what the provider reported. Check availability again before inviting them to quote.
2. **Compare offers against one agreed brief.** Ask each provider to confirm included work, exclusions, deliverables, timing, fee and billing assumptions, and who will do the work. Put material differences side by side, including any optional follow-up priced separately. If only one provider is available, show the buyer that option and let them decide whether to proceed. Before kickoff, agree who accepts each deliverable, what acceptance means, and how missing work will be addressed.
3. **Record what happened.** Track time from the agreed brief to the first usable quote, the number of viable options, why the buyer chose one or declined, and whether the deliverables were accepted on time. Compare the coordination fee with sourcing, review, and rework costs. For a case study, ask permission for the specific details you want to share, such as the customer requirement, the trade-off between proposals, and what the buyer received.

## Information to confirm with Station

Station asked to leave its legal business details pending during the preview. Fill in the verified details when preparing the production release.

| Needed for publication | What to provide |
| --- | --- |
| Company page | Registered contracting name, trade names, jurisdiction, official address, registration and tax identifiers where applicable, domain email, and a working contact route for service issues. Confirm any applicable language and disclosure requirements. |
| Privacy notice | Controller identity and contact, purposes and actual lawful bases, recipient categories, vendors and data locations, transfers and safeguards, retention criteria, rights and contact route, applicable authority, and DPO or representative details if required. |
| Production intake | Final hosting and email providers, operators with access, a monitored inquiry inbox, and approved retention periods for website logs, unanswered inquiries, active prospects, and customer records. |
| Engagement terms | Who contracts and invoices, where the independent specialist is disclosed, review and acceptance of the work, handling of scope changes and disputes, and when specialists can see client data. |

If the operating entity is established in the Netherlands, check Station’s business particulars against official registry records and review the applicable Dutch disclosure and language rules. The brand relationship alone does not establish a registered business or controller. [Dutch business information rules](https://business.gov.nl/regulations/rules-business-correspondence/)

## Website and intake

- Replace the local preview notices at `/company/` and `/privacy/` with the confirmed company details and Article 13 information before enabling public intake. Publish the privacy link beside the form and in the footer. When GDPR applies, tell people which fields are required and what happens if they withhold them. Explain any relevant legitimate interests, transfers, complaint route, consent withdrawal, and qualifying automated decisions. Assess the Article 14 duties if the business receives contact information about someone from a third party. [European Commission guidance on information for individuals](https://commission.europa.eu/law/law-topic/data-protection/information-individuals_en)
- Keep the form limited to the project information and email needed for follow-up. Separate inquiry handling from any marketing. Ask prospects to leave credentials, security evidence, and third-party data out of their initial brief. Establish a separate approved channel for project material that actually needs to be shared.
- Deploy intake behind HTTPS on a supported production stack. Keep the inbox outside publicly served paths, restrict inbox and backup access to named operators, plan deletion and restoration, set appropriate abuse controls, and log operational events without copying briefs into logs. Inventory any infrastructure logs separately, including the hosting layer, reverse proxy, firewall, and email delivery service. Confirm the fields, retention, access, and disclosure for each. Verify a real inquiry can be received and handled by the intended team.
- The preview code has no analytics or marketing cookies. Check the actual deployment, including hosting, consent tools, and future embeds, before deciding whether any consent mechanism is required. [Dutch cookie guidance](https://business.gov.nl/regulations/cookies/)
- Check the service pages and complete inquiry flow by keyboard and screen reader, at narrow widths and enlarged text. Review WCAG 2.2 AA as an engineering target and determine which accessibility requirements apply to the operating entity and offer. [WCAG 2.2](https://www.w3.org/TR/WCAG22/) · [Dutch European Accessibility Act guidance](https://business.gov.nl/regulations/rules-for-accessibility-eaa/)

## Contracts and delivery

- Use the submission reference to match the first reply to the brief. Assign an inbox owner and backup before public intake. The owner checks the inbox during agreed hours, replies from the published Station address with the reference and any scoping questions, then follows up with the available proposal or an update. Check that the whole sequence works with a sample inquiry before accepting live requests.

- Identify the actual contracting party on the proposal and order documents. Document scope, deliverables, acceptance and review ownership, pricing, confidentiality, data access, subcontracting permissions, liability, dispute escalation, and handover. For testing, obtain written authorization from the relevant asset owner and agree scope, restrictions, and stop contacts before work begins.
- Document the selection checks the business actually performs and the evidence it can provide. Publish client names and outcomes only with permission. Keep sample deliverables and fictional scenarios labeled as such. Avoid unverifiable claims about rankings, credentials, or guarantees.
- Use written subcontractor terms covering scope, confidentiality, permitted access, incident escalation, return or deletion, and applicable client requirements. If Dutch contractor rules apply, assess how the work is actually carried out. [Dutch contractor classification guidance](https://business.gov.nl/regulations/employment-relationship-model-agreements-wet-dba/)
- Determine data protection roles per activity. If the contracting entity acts as a processor under GDPR and engages a subprocessor, obtain specific or general prior written authorization and impose corresponding data protection obligations. With general authorization, inform the controller of planned additions or replacements and give it an opportunity to object. Verify any applicable transfer safeguards and maintain enough information for the controller to assess the processing chain. [EDPB guidance on processors and subprocessors](https://www.edpb.europa.eu/documents/opinion-of-the-board-art-64/opinion-222024-on-certain-obligations-following-from-the_en)
- Review the client’s supplier and access requirements before giving a contractor access. Assess additional obligations where the client or engagement falls within a regulated scope, including relevant NIS2 supply-chain requirements or DORA subcontracting obligations. [ENISA NIS2 guidance](https://www.enisa.europa.eu/publications/nis2-technical-implementation-guidance) · [DORA subcontracting rules](https://eur-lex.europa.eu/eli/reg_del/2025/532/oj/eng)

## Organic search launch

Set `CYBER_CONNECT_SITE_ORIGIN` to the final public HTTPS origin when deploying this server. Confirm canonical links and the sitemap contain the intended indexable pages, and remove preview-only noindex labels only where publication and indexing are intended. For a static deployment, reproduce these outputs at build time. Confirm each indexable URL returns 200 and points to itself as canonical. Verify domain ownership in Google Search Console, submit the sitemap, and inspect each service URL. Monitor impressions, clicks, queries, and qualified inquiries by service before expanding the catalog.
