from fpdf import FPDF

# ---- Ten longer demo contracts, about 10 pages each. Keep this file beside app.py ----
# title, file, app role, party A, party B (our side), city, then "Heading|sub // sub" clauses. Parties are fictional.
C = []
def add(title, file, role, a, an, b, bn, city, fee, clauses):
    C.append(dict(title=title, file=file, role=role, a=a, an=an, b=b, bn=bn, city=city, fee=fee,
                  clauses=[x.split("|", 1) for x in clauses.strip().split("\n")]))

add("Master Consulting Agreement", "consulting", "Vendor", "Northwind Foods Pvt Ltd", "Client", "Ms. Priya Nair", "Consultant", "Pune", "Rs. 18,00,000", """
Services|The Consultant shall advise on supply chain redesign, vendor selection, warehouse layout and cost reduction, as set out in Schedule 1. // The Client may add further services by email at any time, and the Consultant shall perform them without any increase in the fee. // The Consultant shall attend the Client's premises in Pune on such days as the Client directs.
Fees and Invoicing|The total fee is Rs. 18,00,000, payable in six equal instalments against invoices raised on completion of each milestone. // The Client shall pay each invoice within 90 days of approving it, and no time limit applies to such approval. // The Client may set off any claim it asserts against any invoice. // No interest is payable on any late payment.
Expenses|Travel, lodging and software expenses are included in the fee. // Any expense exceeding Rs. 25,000 requested by the Client shall be reimbursed only if approved in writing before it is incurred.
Deliverables and Acceptance|Each deliverable is accepted only when the Client's managing director certifies full satisfaction in writing. // Silence for any period shall not amount to acceptance. // The Consultant shall revise rejected deliverables as many times as required without further fee.
Ownership of Work|All intellectual property in every deliverable vests in the Client from the moment of creation, whether or not paid for. // The Consultant also assigns all frameworks, templates and methods owned before the Effective Date that are used in any deliverable.
Restraint|For three years after termination the Consultant shall not advise any business in the food or retail sector anywhere in India. // The Consultant acknowledges this restraint is reasonable and waives any objection.
Delay Charges|The Consultant shall pay Rs. 15,000 for every day a milestone is late, even where the delay is caused by late information from the Client. // These charges are a penalty and are payable in addition to damages.
Liability|The Consultant's liability under this Agreement is unlimited and covers indirect and consequential loss, including lost profit. // The Client's total liability shall not exceed Rs. 50,000.
Indemnity|The Consultant shall indemnify the Client against every claim connected with the services, including claims caused by the Client's own negligence.
Termination|The Client may terminate at any time without notice, and no fee is payable for unaccepted work. // The Consultant may terminate only for non-payment continuing for 180 days.
""")

add("Software Development Agreement", "software_development", "Vendor", "Helio Logistics Limited", "Customer", "Bytecraft Labs LLP", "Developer", "Bengaluru", "Rs. 42,00,000", """
Scope of Development|The Developer shall design, build, test and deploy a fleet tracking platform with web and mobile applications as described in Schedule 1. // The Customer may change the specification at any stage, and such changes shall not extend any date unless the Customer agrees in its sole discretion.
Payment Milestones|The fee is Rs. 42,00,000, payable as 10 percent on signing, 20 percent on beta release and 70 percent six months after final acceptance. // The Customer may withhold the final payment if any defect, however minor, remains open. // Payment is due within 120 days of invoice.
Acceptance Testing|The Customer shall test each release at a time of its choosing. // A release is rejected if the Customer reports any defect, and there is no limit on the number of test cycles.
Source Code and IP|All source code, designs and documentation belong to the Customer on creation. // This includes the Developer's pre-existing libraries, build tools and components, which the Developer may not reuse for any other client.
Open Source|The Developer shall disclose every open source component used and shall not use any licence that requires disclosure of the Customer's source code.
Warranty|The Developer warrants that the platform will be entirely free of errors for five years and shall correct any error within four hours at no charge.
Service Credits|For each hour of downtime the Developer shall pay Rs. 5,000 as a penalty, without any cap, even where the hosting provider causes the downtime.
Data Protection|The Developer shall process personal data of drivers only on the Customer's written instructions and shall apply reasonable security safeguards. // The Developer is solely liable for any breach, including one caused by the Customer's own users.
Liability|The Developer's liability is unlimited for all claims. // The Customer has no liability to the Developer for any indirect loss and its direct liability shall not exceed the fees paid in the previous month.
Termination for Convenience|The Customer may terminate on 3 days' notice and shall have no duty to pay for work in progress. // The Developer must still hand over all code within 24 hours.
""")

add("Executive Employment Agreement", "executive_employment", "Employee", "Zenith Fintech Pvt Ltd", "Company", "Mr. Arjun Rao", "Executive", "Mumbai", "Rs. 48,00,000", """
Appointment and Duties|The Executive is appointed as Head of Product from 1 March 2027 and shall report to the Chief Executive Officer. // The Company may change the designation, duties, reporting line or location at any time without consent or change in pay. // The Executive shall devote all time, including weekends and holidays, as the business requires.
Remuneration|Annual cost to company is Rs. 48,00,000, of which Rs. 16,00,000 is variable pay awarded entirely at the Company's discretion. // The Company may reduce fixed pay on 7 days' notice if business conditions require.
Joining Bonus Clawback|A joining bonus of Rs. 5,00,000 is payable. // If the Executive leaves for any reason within 36 months, including termination by the Company, the Executive shall repay twice the bonus.
Stock Options|The Executive is granted 10,000 options vesting after four years with no interim vesting. // All options, vested or unvested, lapse on the date the Executive gives notice.
Probation|Probation is twelve months and may be extended without limit. During probation the Company may terminate without notice, reason or payment.
Notice Period|The Executive shall give 180 days' notice to resign and the Company may refuse to relieve the Executive until a successor joins. // The Company may terminate on 15 days' notice.
Inventions|Every invention, writing or idea created by the Executive during employment, including outside working hours and unrelated to the business, belongs to the Company.
Non-Compete and Non-Solicit|For two years after leaving, the Executive shall not work for any financial services or technology business in India. // The Executive shall pay Rs. 25,00,000 as liquidated damages for each breach.
Monitoring|The Company may monitor personal devices, messages and social media of the Executive and may share the data with any third party.
Clawback for Misconduct|The Company alone decides whether misconduct has occurred, and may then recover all salary paid in the previous twelve months.
""")

add("Commercial Office Lease", "office_lease", "Client", "Sagar Estates Pvt Ltd", "Lessor", "Lumen Studio LLP", "Lessee", "Hyderabad", "Rs. 2,40,000", """
Premises and Term|The Lessor leases the third floor measuring 3,200 square feet for five years from 1 April 2027. // The Lessor may relocate the Lessee to any other floor or building on 15 days' notice at the Lessee's cost.
Rent and Escalation|Monthly rent is Rs. 2,40,000, payable in advance by the first day of each month. // Rent increases by 15 percent every year and the Lessor may impose further increases at any time.
Security Deposit|The Lessee shall pay Rs. 14,40,000 as deposit, without interest. // The Lessor may deduct any sum it considers fit and shall refund the balance within 270 days after vacation.
Maintenance Charges|The Lessee shall pay maintenance charges as fixed by the Lessor from time to time, with no statement of accounts.
Repairs|The Lessee shall bear all repairs, including structural repairs, roof leakage, lift replacement and fire safety upgrades.
Lock-in|The lock-in period is five years. If the Lessee leaves early, rent for the entire remaining term is payable at once and the deposit is forfeited.
Termination by Lessor|The Lessor may terminate on 30 days' notice without reason and without compensation for the Lessee's fit-out.
Late Payment|A penalty of Rs. 5,000 per day applies to any late payment, in addition to interest at 3 percent per month.
Entry and Access|The Lessor may enter the premises at any time without notice and may remove the Lessee's goods if any sum is unpaid.
Indemnity and Liability|The Lessee shall indemnify the Lessor for all loss arising in the building, whatever the cause. // The Lessor has no liability for any loss, including loss caused by its own negligence.
""")

add("Cloud Hosting Services Agreement", "cloud_hosting", "Client", "Stratus Grid Private Limited", "Provider", "Medisure Diagnostics LLP", "Customer", "Chennai", "Rs. 9,60,000", """
Hosting Services|The Provider shall host the Customer's diagnostic reporting system on its servers as described in Schedule 1. // The Provider may change, suspend or withdraw any feature or server location at any time without notice.
Charges|The annual charge is Rs. 9,60,000, payable yearly in advance and not refundable. // The Provider may revise charges at any time and the Customer shall pay the revised amount.
Auto Renewal|The initial term is three years and renews for further three year terms unless the Customer gives notice at least 180 days before expiry.
Service Levels|The Provider will use reasonable efforts to keep the service available. No uptime is promised and no credit is given for any outage.
Customer Data|All data uploaded, including patient reports, becomes the property of the Provider, which may analyse, sell or share it.
Security and Breach|The Provider gives no undertaking about security and need not notify the Customer of any personal data breach.
Suspension|The Provider may suspend service immediately if any invoice is one day overdue and may charge Rs. 20,000 as a reactivation fee.
Liability|The Provider's total liability shall not exceed Rs. 10,000. The Customer's liability to the Provider is unlimited.
Indemnity|The Customer shall indemnify the Provider against all claims, including claims caused by the Provider's own negligence or breach.
Exit|On termination the Provider may delete all Customer data at once and has no duty to return a copy or assist migration.
""")

add("Manufacturing and Supply Agreement", "supply", "Vendor", "Orbit Appliances Limited", "Buyer", "Kaveri Components Pvt Ltd", "Supplier", "Coimbatore", "Rs. 75,00,000", """
Supply Obligation|The Supplier shall manufacture and supply moulded components as described in Schedule 1. // The Buyer is not obliged to order any minimum quantity, but the Supplier shall keep capacity for 50,000 units each month.
Price|The annual contract value is estimated at Rs. 75,00,000. // Prices are fixed for three years irrespective of changes in raw material or power costs, while the Buyer may reduce prices on notice.
Payment Terms|The Buyer shall pay within 150 days of receipt and only after its own customer has paid for the finished appliance.
Delivery and Delay|Time is of the essence. The Supplier shall pay Rs. 50,000 for every day of delay and the Buyer may also cancel the order without payment.
Inspection and Rejection|The Buyer may reject goods at any time within two years of delivery without giving reasons, and the Supplier shall refund the price and bear all freight.
Tooling|All moulds and tooling, including those paid for by the Supplier, belong to the Buyer and shall be surrendered on demand without compensation.
Product Liability|The Supplier's liability for any recall, injury or lost profit is unlimited, whether or not the defect arose from the Buyer's design.
Exclusivity|The Supplier shall not supply any similar component to any other appliance manufacturer during the term and for two years afterwards.
Termination|The Buyer may terminate at any time without notice and need not purchase finished stock or raw material. // The Supplier may not terminate during the three year term.
""")

add("Franchise Agreement", "franchise", "Client", "Chai Junction Foods Private Limited", "Franchisor", "Mr. Vikram Shah", "Franchisee", "Ahmedabad", "Rs. 12,00,000", """
Grant of Franchise|The Franchisor grants a non-exclusive right to run one tea outlet under its brand in Ahmedabad for seven years. // The Franchisor may open its own or other franchised outlets next to the Franchisee's outlet.
Fees and Royalty|The entry fee is Rs. 12,00,000 and is not refundable. Royalty is 9 percent of gross sales, subject to a minimum of Rs. 60,000 each month.
Mandatory Purchases|The Franchisee shall buy all ingredients, equipment and packaging from the Franchisor at prices the Franchisor may change at any time.
Operations Manual|The Franchisee shall follow the operations manual, which the Franchisor may amend at any time at the Franchisee's cost, including full refurbishment.
Marketing Fund|The Franchisee shall pay 4 percent of sales to a marketing fund, which the Franchisor may spend as it likes without any accounts.
Audit|The Franchisor may audit at any time, and any shortfall attracts a penalty of Rs. 1,00,000 in addition to the unpaid royalty.
Transfer|The Franchisee may not transfer the business under any circumstances, including death or illness. The Franchisor may transfer this Agreement freely.
Termination|The Franchisor may terminate immediately for any breach, however small. All fees are forfeited and the outlet equipment passes to the Franchisor.
Post Term Restraint|For five years after termination the Franchisee and family members shall not run any food or beverage business in India.
Indemnity|The Franchisee shall indemnify the Franchisor against all claims, including claims from ingredients supplied by the Franchisor.
""")

add("Digital Marketing Retainer Agreement", "marketing_retainer", "Vendor", "Urban Nest Furniture Pvt Ltd", "Client", "Pixel Pulse Media LLP", "Agency", "Delhi", "Rs. 1,50,000", """
Services|The Agency shall manage search, social media and email campaigns and produce creative material as listed in Schedule 1. // The Client may require additional campaigns at any time within the same retainer.
Retainer and Media Spend|The retainer is Rs. 1,50,000 per month. // The Agency shall pay media platforms from its own funds and the Client shall reimburse within 90 days, only if results are satisfactory in the Client's opinion.
Performance Guarantee|The Agency guarantees a 40 percent increase in sales each quarter, failing which it shall refund the entire retainer for that quarter.
Approvals|The Client may withdraw approval of material after publication, and the Agency shall bear all resulting costs.
Intellectual Property|All concepts, including those rejected or never used, belong to the Client, together with the Agency's templates and software tools.
Third Party Claims|The Agency is solely responsible for claims about any material, including images and product claims supplied by the Client.
Confidentiality|The Agency shall keep all information secret forever. The Client may disclose the Agency's rates and strategies to any competitor agency.
Non-Solicitation|The Agency shall not serve any home furnishing brand for two years after termination and shall pay Rs. 10,00,000 for any breach.
Term and Termination|The Client may terminate without notice at any time. The Agency must give 180 days' notice and continue work during it.
Liability|The Agency's liability is unlimited, including for lost sales and damage to reputation.
""")

add("Founders Investment Agreement", "investment", "Client", "Summit Seed Capital LLP", "Investor", "Agrosense Technologies Pvt Ltd", "Company", "Pune", "Rs. 1,50,00,000", """
Investment|The Investor shall invest Rs. 1,50,00,000 for compulsorily convertible preference shares representing 22 percent on a fully diluted basis. // The Investor may withdraw before payment for any reason without liability.
Tranches|The amount is payable in three tranches, the last two only if the Investor is satisfied with progress in its sole discretion.
Board and Veto|The Investor may appoint two of three directors and holds a veto over hiring, budgets, products and any spending above Rs. 50,000.
Liquidation Preference|On any sale or winding up the Investor first receives three times its investment and then also shares in the balance.
Anti-Dilution|Any later issue at a lower price entitles the Investor to full ratchet adjustment at no further payment.
Founder Vesting|All founder shares are unvested for five years. The Investor may repurchase them at face value if a founder leaves for any reason.
Founder Guarantee|Each founder personally guarantees repayment of the whole investment with 24 percent interest if targets are missed.
Exit Obligation|If no exit occurs within four years, the Company and founders shall buy back the Investor's shares at three times the investment.
Restraint|No founder shall engage in any agriculture or technology business for five years after ceasing to hold shares.
Indemnity|The Company and founders shall indemnify the Investor without any limit of amount or time for any loss of value of the shares.
""")

add("Event Management Services Agreement", "event_management", "Client", "Grand Occasions Events Pvt Ltd", "Organiser", "Ms. Sneha Kulkarni", "Client", "Navi Mumbai", "Rs. 8,50,000", """
Event Services|The Organiser shall plan and run a wedding reception for 400 guests on 14 May 2027, including venue, catering, decor and photography. // The Organiser may substitute any venue, vendor or menu without consent.
Price and Payment|The price is Rs. 8,50,000, of which 90 percent is payable on signing. // The Organiser may add charges after the event, payable within 3 days.
Cancellation by Client|If the Client cancels for any reason, including illness or government restriction, all sums paid are forfeited and the balance remains payable.
Cancellation by Organiser|The Organiser may cancel at any time and shall refund only what it has not spent, within 180 days, without interest.
Guest Numbers|Each guest above 400 is charged at Rs. 3,000, as counted by the Organiser alone.
Damage|The Client shall pay for any damage to the venue caused by anyone, including the Organiser's own staff and vendors.
Photographs|The Organiser owns all photographs and videos and may publish images of guests, including children, for advertising without consent.
Liability|The Organiser has no liability for food poisoning, injury or theft. Its total liability for any cause shall not exceed Rs. 5,000.
Complaints|Any complaint must be made during the event itself, after which the service is deemed fully satisfactory.
Disputes Fee|A party raising any dispute shall first deposit Rs. 1,00,000 with the Organiser.
""")

E = {}
def x(f, s): E[f] = [l.split("|", 1) for l in s.strip().split("\n")]
x("consulting", """
Discovery Phase|Within fifteen Business Days the Consultant shall interview warehouse, procurement and finance staff, visit the two main depots and collect twelve months of order, stock and freight data. // The Client shall supply that data in a usable format. // The Consultant shall deliver a baseline report showing current cost per order, stock turns, fill rate and damage rate.
Recommendations Report|The Consultant shall present at least two options for the warehouse layout and vendor mix, each with estimated cost, saving, timeline and risk. // Assumptions behind each estimate shall be stated. // The Client decides which option to adopt and bears responsibility for that decision.
Implementation Support|For four months after the report the Consultant shall assist with tendering, vendor negotiation and staff training, for up to eight days each month. // Days not used in a month lapse.
Key Person|Ms. Priya Nair shall perform the services personally and may engage an assistant only with the Client's written consent. // If she is unwell for more than ten Business Days, the Client may terminate without paying for the unfinished milestone.
Conflicts of Interest|The Consultant shall disclose any commission, shareholding or family interest in a vendor being evaluated. // Where such an interest exists, the Client may exclude the vendor or appoint another adviser for that evaluation.
Milestone Schedule|The six milestones are: baseline report by 30 April 2027; options report by 15 June 2027; layout design by 31 July 2027; vendor tender by 30 September 2027; transition plan by 31 October 2027; and closing review by 31 December 2027.
""")
x("software_development", """
Functional Modules|The platform comprises vehicle registration, live location, route planning, driver application, fuel log, maintenance alerts, customer notifications and management reports. // Each module has its own acceptance checklist to be agreed within thirty days.
Performance Standards|The platform shall support 2,000 vehicles and 500 concurrent users, show a location update within ten seconds and load common screens within three seconds on a 4G connection.
Project Governance|The Developer shall work in two week sprints, demonstrate progress at the end of each and maintain a shared backlog. // Missed Customer feedback does not move any delivery date.
Key Personnel|The Developer shall assign a project lead, two backend engineers, one mobile engineer and one tester, and shall not replace any of them without the Customer's written consent.
Hosting and Third Party Costs|The Developer shall pay all hosting, map and messaging charges during development and for twelve months after launch.
Release Plan|The alpha release is due by 31 May 2027, the beta release by 31 August 2027 and the production release by 30 November 2027. // Each release includes source code, build instructions, test results and user documentation.
""")
x("executive_employment", """
Responsibilities|The Executive shall own the product roadmap, lead a team of product managers and designers, approve releases with the engineering head and present quarterly results to the board.
Place of Work and Travel|The base location is Mumbai with a minimum of five days each week in office. // The Company may require travel or relocation to any city in India or abroad on 7 days' notice without a relocation allowance.
Leave|The Executive is entitled to twelve days of paid leave each year, which lapse if unused. // Leave already approved may be cancelled by the Company at any time.
Benefits|The Company shall provide group health insurance of Rs. 5,00,000 and a laptop. // Benefits may be withdrawn or changed at the Company's discretion.
Performance Review|Performance is reviewed twice a year against targets set by the Company, which may revise the targets during the review period.
Garden Leave|During notice the Company may bar the Executive from work and contact with colleagues, and need not pay variable pay for that period.
Return of Property|On leaving, the Executive shall return all property. // The Company may withhold the full and final settlement until it is satisfied, without any time limit.
""")
x("office_lease", """
Permitted Use|The premises shall be used only as a design studio and ancillary office. // Signage, partitions and electrical changes require the Lessor's prior written approval.
Fit-Out Period|The Lessee has a fit-out period of 45 days from handover. Rent is payable during this period although the premises cannot be used for business.
Utilities|Electricity and water are billed by the Lessor at rates it determines, with a fixed addition of 20 percent for administration.
Parking and Common Areas|The Lessee may use six car parking spaces. // The Lessor may withdraw or reallocate them at any time without reducing rent.
Restoration|On vacating, the Lessee shall restore the premises to bare shell condition at its own cost and leave behind any fitting the Lessor wishes to keep, without payment.
Title and Quiet Enjoyment|The Lessor states that it owns the building. // It gives no undertaking about mortgages, approvals, occupancy certificate or uninterrupted possession.
Renewal|The Lessee may request renewal nine months before expiry. // Renewal and the new rent are entirely at the Lessor's discretion.
""")
x("cloud_hosting", """
Onboarding and Migration|The Provider shall import five years of patient records from the Customer's existing server. // The Provider is not responsible for records lost or altered during import.
Support|Support is available by email from 10 am to 5 pm on Business Days. // No response or resolution time is promised.
Backups|The Provider may take backups at intervals it chooses. // Restoring a backup is charged at Rs. 40,000 for each request and success is not assured.
Acceptable Use|The Customer shall not load unlawful content, share logins or test the security of the service. // The Provider alone decides whether this clause has been breached.
Users and Capacity|The charge covers 25 named users and 500 GB of storage. // Each extra user costs Rs. 1,200 a month, measured at the Provider's discretion.
Maintenance Windows|The Provider may take the service offline for maintenance at any time, including clinic hours, without advance notice.
Audit and Location|The Provider need not disclose where data is stored and may refuse any audit or security questionnaire.
""")
x("supply", """
Forecasts and Orders|The Buyer shall share a rolling six month forecast, which does not bind the Buyer. // A purchase order is binding on the Supplier when sent, whether or not acknowledged.
Specifications and Changes|Components shall match the drawings and material grades issued by the Buyer. // The Buyer may change drawings at any time and the Supplier shall absorb the cost of new tools and scrapped material.
Quality System|The Supplier shall maintain a documented quality system, keep batch traceability for seven years and allow inspection of its factory without notice.
Packaging and Delivery|Goods shall be delivered to the Buyer's Coimbatore plant in returnable crates. // Risk passes only when the Buyer has inspected the goods, however long after delivery that is.
Warranty Period|The Supplier warrants each component for five years from the sale of the finished appliance and shall bear replacement, labour and transport costs.
Capacity and Buffer Stock|The Supplier shall hold two months of finished stock at its own cost. // The Buyer has no duty to buy that stock.
Business Continuity|The Supplier shall keep a second source for each raw material and bear any price difference.
""")
x("franchise", """
Site and Fit-Out|The Franchisee shall find premises of at least 250 square feet approved by the Franchisor and fit it out using only the Franchisor's appointed contractor within 90 days.
Training|The Franchisor shall provide seven days of training for up to three staff. // Further training costs Rs. 15,000 per person per day.
Opening Hours and Staff|The outlet shall open from 7 am to 11 pm every day of the year. // The Franchisee is solely responsible for staff wages, licences and food safety registration.
Pricing and Offers|The Franchisor fixes menu prices and may require discounts or free items, the cost of which the Franchisee bears.
Supply Terms|Orders for ingredients must be paid in advance. // The Franchisor is not liable for late, short or spoiled deliveries.
Reporting|The Franchisee shall submit daily sales from the approved billing system and audited accounts each year.
Renewal|Renewal requires a fresh entry fee of Rs. 12,00,000, full refurbishment and the Franchisor's consent, which it may refuse without reasons.
""")
x("marketing_retainer", """
Monthly Deliverables|Each month the Agency shall deliver a content calendar, twenty social posts, four short videos, two email campaigns, search campaign management and a performance report.
Turnaround|The Agency shall respond to requests within two hours, including nights and weekends, and deliver changes within one day.
Team|The Agency shall assign an account lead, a designer, a copywriter and a media buyer. // The Client may demand replacement of any of them at once.
Platform Accounts|Advertising and social accounts shall be opened in the Client's name. // The Agency shall give the Client full access and hand over passwords on demand.
Reporting and Metrics|Reports shall show spend, reach, clicks, enquiries and attributed sales. // The Client alone decides how sales are attributed.
Brand Guidelines|Material shall follow the Client's brand guidelines, which the Client may change without notice, with all rework at the Agency's cost.
Advertising Standards|The Agency shall ensure all material complies with applicable advertising rules and clearly marks paid promotions.
""")
x("investment", """
Use of Funds|The investment shall be used for sensor manufacturing, field staff, software and working capital as set out in an annual budget approved by the Investor.
Conditions Precedent|Before each tranche the Company shall deliver board and shareholder approvals, an updated shareholding table, a compliance certificate and any other document the Investor may ask for.
Information Rights|The Company shall give monthly accounts within seven days, audited accounts within sixty days and immediate notice of any dispute or notice from an authority.
Transfer Restrictions|Founders shall not transfer any share without the Investor's consent. // The Investor may transfer its shares to anyone, including a competitor.
Drag Along|The Investor may at any time require all founders to sell their shares to a buyer it chooses, at a price it accepts.
Right of First Refusal|The Investor has a right to buy any shares or securities offered to any other person, at a 25 percent discount.
Exclusivity|For twelve months the Company shall not discuss investment with anyone else, although the Investor remains free to fund competitors.
""")
x("event_management", """
Schedule of Events|The reception runs from 6 pm to 11 pm at a venue in Navi Mumbai seating 450, with decor setup from noon. // The Organiser may change timings if its vendors require it.
Catering|The menu includes eight starters, a main course of twelve dishes and four desserts. // Quantities are estimated by the Organiser, which is not responsible if food runs short.
Decor and Sound|Decor includes a stage, entrance arch, table flowers and lighting. // Music must stop at the time fixed by local rules and no refund is given for lost time.
Photography Delivery|Edited photographs and a highlights video are to be delivered within 180 days. // Delay or loss of footage gives no right to any refund.
Permits|The Client shall obtain every licence for music, liquor and public gatherings and pay any fine arising at the event.
Client Changes|A change requested within 45 days of the event costs 25 percent of the total price in addition to the cost of the change.
Vendor Payments|The Organiser may collect advances in the Client's name. // It need not produce bills or disclose commissions received from vendors.
""")

# Standard provisions shared by all contracts. {a}/{b} are the party names used in that contract.
GENERAL = """
Definitions|In this Agreement, "Business Day" means a day other than a Saturday, Sunday or public holiday in {city}; "Confidential Information" means non-public commercial, technical or personal information disclosed by one party to the other; "Effective Date" means the date of the last signature below; and "Losses" means claims, damages, costs and reasonable legal fees. // Headings are for convenience only and do not affect meaning. Words in the singular include the plural. // A reference to a law includes that law as amended or re-enacted from time to time. // If a Schedule conflicts with a numbered clause, the numbered clause prevails.
Representations|Each party represents that it has the capacity and authority to enter into this Agreement and that the person signing for it is duly authorised. // Each party represents that performing this Agreement will not breach any other contract, court order or law that binds it. // Each party shall promptly tell the other if any representation ceases to be true.
Cooperation|Each party shall nominate a representative who is responsible for day to day coordination and shall notify any change in writing. // The representatives shall meet at least once every month, in person or by video call, to review progress, open issues and risks, and shall keep a short written record of each meeting. // Each party shall give the other the information, access and decisions reasonably needed to perform this Agreement, and shall do so without unreasonable delay.
Compliance with Law|Each party shall comply with all laws that apply to its performance, including laws on taxation, labour, environment, health and safety, and prevention of corruption. // Neither party shall offer or accept any improper payment or benefit in connection with this Agreement. // Each party shall obtain and maintain the licences and registrations required for its own activities.
Taxes|All amounts are stated exclusive of goods and services tax, which shall be charged at the applicable rate against a valid tax invoice. // Where tax is required to be deducted at source, the paying party shall deduct it, deposit it with the authority and provide the certificate within the time allowed by law. // Each party bears its own taxes on income.
Records and Audit|Each party shall keep accurate records relating to this Agreement for at least three years after it ends. // Either party may, on fifteen Business Days' written notice and not more than once a year, inspect the records of the other that are reasonably needed to verify amounts paid or payable. // The inspecting party shall bear its own costs and shall treat what it sees as Confidential Information.
Personal Data|Each party shall handle personal data received under this Agreement only for the purposes of this Agreement and in accordance with the Digital Personal Data Protection Act 2023 and rules under it, to the extent in force. // Each party shall apply reasonable security safeguards and limit access to persons who need the data. // Subject to any specific term above, a party that becomes aware of a personal data breach shall inform the other without undue delay.
Confidential Information Exceptions|Obligations of confidence do not apply to information that is or becomes public without breach, was lawfully known to the recipient before disclosure, is received from a third party free of restriction, or is developed independently. // A party may disclose information where required by law or a competent authority, after giving notice where the law permits. // This clause is subject to any more specific confidentiality term above.
Insurance|Each party shall maintain such insurance as a prudent business of its size would hold for the risks arising from its own performance. // On reasonable request a party shall provide evidence that the insurance is in force. // Holding insurance does not by itself limit or enlarge any liability under this Agreement.
Force Majeure|Neither party is liable for delay or failure caused by events beyond its reasonable control, including flood, earthquake, fire, epidemic, war, riot, strike not limited to its own workforce, or action of government. // The affected party shall notify the other within five Business Days, take reasonable steps to limit the effect, and resume performance as soon as possible. // This clause does not excuse payment of amounts already due. // If the event continues for more than ninety days, either party may end this Agreement by written notice.
Assignment and Subcontracting|Subject to any specific term above, neither party shall assign its rights or obligations without the prior written consent of the other, which shall not be unreasonably withheld. // A party that engages a subcontractor remains responsible for the acts and omissions of that subcontractor. // This Agreement binds the successors and permitted assigns of each party.
Notices|Every notice shall be in writing and delivered by hand, registered post, reputed courier or email to the address a party has last notified. // A notice delivered by hand is effective on delivery, by post or courier on the third Business Day, and by email on the next Business Day if no failure message is received. // Notice of breach, termination or dispute sent by email shall also be sent by courier.
Relationship of the Parties|This Agreement does not create a partnership, joint venture, agency or, unless expressly stated, employment. // Neither party may bind the other or make any representation on its behalf without written authority.
Intellectual Property of Third Parties|Neither party shall knowingly use material in performing this Agreement that infringes the rights of a third party. // A party receiving a claim of infringement relating to the other's material shall inform the other promptly and shall not admit liability without consultation.
Publicity|Neither party shall issue a public statement about this Agreement or use the other's name or logo without prior written consent, except where the law requires it or a specific term above permits it.
Dispute Escalation|A dispute shall first be referred in writing to the representatives, who shall try to resolve it within ten Business Days. // Failing that, it shall be referred to a senior officer or the principal of each party for a further ten Business Days. // Nothing in this clause prevents a party from seeking urgent interim relief from a court.
Arbitration|A dispute not resolved under the escalation procedure shall be referred to arbitration under the Arbitration and Conciliation Act 1996 by a sole arbitrator appointed by {a}. // The seat of arbitration is {city} and the language is English. // The arbitrator's fees shall be borne by {b} unless {a} agrees otherwise. // The courts at New Delhi have exclusive jurisdiction.
Governing Law|This Agreement is governed by the laws of India.
Survival|Clauses which by their nature are meant to continue, including those on confidentiality, ownership, payment, liability, indemnity, restraint and disputes, survive expiry or termination. // Ending this Agreement does not affect rights that have already accrued.
Amendment and Waiver|No amendment is effective unless in writing and signed by both parties, except where a specific term above allows one party to make a change. // A failure or delay in exercising a right is not a waiver of it, and a single exercise does not prevent a further exercise.
Severability|If a provision is held invalid or unenforceable, the remaining provisions continue in force, and the parties shall negotiate in good faith a valid replacement that reflects the original intention as closely as possible.
Entire Agreement|This Agreement and its Schedules are the whole agreement on their subject and replace earlier proposals, discussions and understandings. // Each party confirms that it has not relied on any statement not set out here.
Counterparts and Signature|This Agreement may be signed in counterparts, including by electronic signature, each of which is an original and all of which form one instrument.
Business Continuity and Security|Each party shall keep reasonable plans for continuing its performance after a fire, system failure or loss of key staff, and shall review them at least once a year. // Each party shall protect passwords, access cards and systems supplied by the other, give access only to named persons, and withdraw it when a person no longer needs it. // A party shall tell the other within two Business Days of discovering misuse of any such access.
Complaints and Remedial Plans|A party dissatisfied with performance may serve a written notice describing the shortfall with reasonable detail. // The other party shall respond within five Business Days with a plan stating the cause, the corrective steps and the dates for each. // Service of a plan does not remove any right or remedy available under another clause.
Electronic Records|The parties may exchange approvals, orders and notes electronically. // Each party shall retain the exchange in a form that shows who sent it and when. // Where a clause requires a signed writing, an informal chat message is not sufficient.
Costs|Each party bears its own legal and other costs of preparing and signing this Agreement. // Stamp duty, if payable, shall be borne by {b}.
Further Assurance|Each party shall sign the documents and do the acts reasonably necessary to give full effect to this Agreement, at its own cost unless stated otherwise.
"""
SCHEDULES = [
 ("Schedule 1 - Scope and Deliverables", "The scope is the subject matter described in the clauses above. Work is organised in four stages. Stage A, discovery: the parties confirm requirements, contacts, dependencies and a written plan within fifteen Business Days of the Effective Date. Stage B, preparation: each party provides the materials, access and approvals listed in the plan. Stage C, performance: obligations are carried out according to the plan, with a written status note every two weeks stating work done, work pending, risks and decisions needed. Stage D, review and closure: the parties check the results against the plan, record open items and agree dates to close them."),
 ("Schedule 2 - Commercial Summary", "Headline value: {fee}. Invoices shall state the period covered, the clause under which the amount arises, the tax charged and the bank details for payment. A party disputing an invoice shall state the disputed amount and reason in writing. Credits and refunds shall be shown separately and not netted without explanation. The timing and conditions of payment are those in the numbered clauses, which prevail over this summary."),
 ("Schedule 3 - Contacts, Reporting and Escalation", "Operational matters go to the nominated representative. Commercial matters go to the finance contact. Legal notices follow the Notices clause. Level 1: representatives, response within two Business Days. Level 2: department heads, response within five Business Days. Level 3: principal officers, response within ten Business Days. The reporting record shall include meeting notes, status notes, change requests and their approval or refusal, and a list of open issues with an owner and target date for each."),
 ("Schedule 4 - Change Request Procedure", "A change request shall describe the change, the reason for it, its effect on dates, cost, quality and risk, and the person requesting it. The other party shall assess the request and reply within seven Business Days. Where a numbered clause lets one party change terms without the other's agreement, that clause applies instead of this procedure."),
 ("Schedule 5 - Handover Checklist", "On expiry or termination each party shall list the documents, materials, equipment, credentials and data of the other that it holds; return or destroy them as required by the numbered clauses; revoke system access; settle undisputed amounts; and confirm completion in writing. A final joint note shall record anything still outstanding and the date by which it will be done."),
]
def long_pdf(c, lead):
    p = FPDF(); p.set_margins(22, 20, 22); p.set_auto_page_break(True, 20)
    def footer():
        p.set_y(-14); p.set_font("Helvetica", size=8); p.cell(0, 6, f"Fictional sample for testing only - Page {p.page_no()}", align="C")
    p.footer = footer
    def write(t, style="", size=11, gap=2.5, align="L"):
        p.set_font("Helvetica", style, size); p.multi_cell(0, lead if size <= 11 else 9, t, align=align, new_x="LMARGIN", new_y="NEXT"); p.ln(gap)
    p.add_page()
    write(c["title"].upper(), "B", 16, 6, "C")
    write(f'This {c["title"]} is made at {c["city"]} between {c["a"]} (the {c["an"]}) and {c["b"]} (the {c["bn"]}), each a party and together the parties.')
    write(f'Background: the parties wish to record the terms of their arrangement, with a headline value of {c["fee"]}. In consideration of the mutual promises below, the parties agree as follows.')
    general = [x.split("|", 1) for x in GENERAL.strip().split("\n")]
    for n, (head, body) in enumerate([general[0]] + c["clauses"] + E[c["file"]] + general[1:], 1):
        if p.will_page_break(30): p.add_page()
        write(f"{n}. {head}", "B", 11, 1)
        for i, sub in enumerate(body.split(" // ")):
            sub = sub.replace("{city}", c["city"]).replace("{a}", f'the {c["an"]}').replace("{b}", f'the {c["bn"]}')
            write(f"({chr(97 + i)}) {sub}", gap=1.8)
    for head, body in SCHEDULES:
        if p.will_page_break(45): p.add_page()
        p.ln(3); write(head.upper(), "B", 11); write(body.replace("{fee}", c["fee"]))
    if p.will_page_break(75): p.add_page()
    p.ln(6); write("SIGNATURES", "B")
    for party, label in ((c["a"], c["an"]), (c["b"], c["bn"])):
        write(f"For {party} ({label})\nSignature: ______________________\nName: ___________________________\nDate: ___________________________", gap=6)
    return bytes(p.output())

LEADS = {'consulting': 6.9, 'software_development': 7.4, 'executive_employment': 7.4, 'office_lease': 7.4, 'cloud_hosting': 7.4, 'supply': 7.7, 'franchise': 7.7, 'marketing_retainer': 7.7, 'investment': 7.7, 'event_management': 7.7}  # line height that gives each one 10 pages
LONG_SAMPLES = {f'{c["title"]}, 10 pages (role: {c["role"]})': c for c in C}
