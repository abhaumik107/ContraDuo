"""Short demo contracts."""
from fpdf import FPDF

# Demo contracts. All parties are fictional and each mixes fair terms with risky ones.
SAMPLES = {
    "Freelance services (role: Vendor)": """SERVICES AGREEMENT
This Agreement is made between Meridian Retail Pvt Ltd, Pune (the Client) and Asha Kulkarni, an independent designer (the Vendor).
1. Scope of Work
The Vendor shall design and build the Client's online store, including product pages, checkout and an admin panel. The Client may add to or change the scope at any time, and such changes shall not alter the fee or the delivery date.
2. Term and Delivery
This Agreement runs for twelve months. The Vendor shall deliver each milestone on the date set by the Client. Time is of the essence.
3. Fees and Payment
The fee is Rs. 6,00,000. The Client shall pay invoices within 120 days, and only after the Client is paid by its own customer. The Client may withhold any amount it disputes, without giving reasons.
4. Acceptance
Work is accepted only when the Client confirms in writing that it is fully satisfied. The Vendor shall redo rejected work any number of times at no extra cost.
5. Intellectual Property
The Vendor assigns to the Client all intellectual property in the work, including pre-existing tools, code libraries and templates owned by the Vendor before this Agreement.
6. Confidentiality
The Vendor shall keep all information about the Client secret forever. The Client has no confidentiality duty towards the Vendor.
7. Liability
The Vendor's liability for any direct or indirect loss, including lost profit, is unlimited.
8. Penalty
The Vendor shall pay Rs. 10,000 for every day of delay, whether or not the Client suffers any loss.
9. Termination
The Client may terminate at any time without notice or payment for work done. The Vendor may not terminate before the end of the term.
10. Non-Compete
The Vendor shall not work for any business in the retail industry for three years after termination.
11. Disputes
Disputes go to a sole arbitrator appointed by the Client's Managing Director. The venue is Mumbai.
""",
    "Employment (role: Employee)": """EMPLOYMENT AGREEMENT
This Agreement is made between Vertex Analytics Pvt Ltd, Bengaluru (the Company) and Rohan Mehta (the Employee).
1. Appointment
The Employee is appointed as Software Engineer from 1 February 2027. The Company may change the role, team, shift or work location at its sole discretion without any change in pay.
2. Probation
The Employee is on probation for twelve months, which the Company may extend without limit. During probation the Company may end employment at once without notice or reason.
3. Compensation
Annual pay is Rs. 9,00,000, of which 30 percent is variable and payable only if the Company decides so.
4. Working Hours
The Employee shall work such hours as the business requires, including weekends, without overtime pay.
5. Notice Period
The Employee must give 120 days' written notice to resign. The Company may terminate by giving 7 days' notice.
6. Training Bond
If the Employee leaves within three years, the Employee shall pay Rs. 3,00,000 as a penalty, regardless of the actual cost of training.
7. Intellectual Property
All ideas and inventions created by the Employee, including those made outside working hours and unrelated to the business, belong to the Company.
8. Non-Compete
For two years after leaving, the Employee shall not join any competitor or start any similar business anywhere in India.
9. Confidentiality
The Employee shall protect the Company's confidential information during employment and for an unlimited period afterwards.
10. Personal Data
The Company may collect, monitor and share any personal data of the Employee, including from personal devices used for work.
11. Disputes
Courts in Bengaluru have exclusive jurisdiction.
""",
    "Software subscription (role: Client)": """SOFTWARE SUBSCRIPTION AGREEMENT
This Agreement is made between CloudNest Technologies Pvt Ltd (the Vendor) and Sunrise Clinics LLP (the Client).
1. Subscription
The Vendor provides patient booking and billing software. The Vendor may remove or change any feature at any time without notice.
2. Term and Renewal
The initial term is three years. It renews automatically for further three year terms unless the Client gives written notice at least 180 days before expiry.
3. Fees
Fees are payable yearly in advance and are not refundable. The Vendor may increase fees at any time and the Client must pay the new fee.
4. Service Levels
The Vendor will try to keep the service available. No uptime is promised and no credit is given for outages.
5. Data Ownership
All data entered into the software, including patient records, becomes the property of the Vendor, which may sell or share it.
6. Data Protection
The Vendor gives no undertaking about security and is not required to report any breach of personal data.
7. Warranties
The software is provided as is. The Vendor gives no warranty of any kind.
8. Liability
The Vendor's total liability shall not exceed Rs. 1,000. The Client's liability to the Vendor is unlimited.
9. Indemnity
The Client shall indemnify the Vendor against all claims, including claims caused by the Vendor's own negligence.
10. Termination
The Vendor may suspend or terminate immediately for any reason. The Client may not terminate before the term ends.
11. Exit
On termination the Vendor may delete all Client data at once, with no duty to return a copy.
12. Disputes
Disputes go to arbitration before a sole arbitrator chosen by the Vendor, seated in Hyderabad.
""",
    "Flat rental (role: Client)": """LEAVE AND LICENSE AGREEMENT
This Agreement is made between Mr. S. Patil (the Licensor) and Ms. Neha Iyer (the Licensee) for a flat in Navi Mumbai.
1. Term
The license is for eleven months from 1 January 2027.
2. License Fee
The monthly fee is Rs. 25,000, payable by the first day of each month. The Licensor may raise the fee at any time during the term.
3. Security Deposit
The Licensee shall pay Rs. 1,50,000. The Licensor may deduct any amount he thinks fit and shall return the balance within 180 days after vacating, without interest.
4. Lock-in
The Licensee cannot leave during the term. If the Licensee leaves early, the whole deposit is forfeited and the fee for the remaining months is payable.
5. Termination by Licensor
The Licensor may require the Licensee to vacate within 7 days without giving any reason.
6. Repairs
The Licensee shall bear the cost of all repairs, including structural damage and seepage.
7. Entry
The Licensor may enter the flat at any time without informing the Licensee.
8. Late Payment
Late fee attracts a penalty of Rs. 1,000 per day.
9. Indemnity
The Licensee shall indemnify the Licensor for any loss arising in the flat, whatever the cause.
10. Disputes
The decision of the Licensor on any dispute shall be final and binding.
""",
    "Non-disclosure (role: Vendor)": """NON-DISCLOSURE AGREEMENT
This Agreement is made between Orion Ventures Pvt Ltd (the Disclosing Party) and Kabir Studio (the Recipient).
1. Purpose
The parties wish to discuss a possible product partnership.
2. Confidential Information
All information of any kind shared before or after this date is confidential, including information that is already public or already known to the Recipient.
3. Obligations
The Recipient shall not disclose or use the information. The Disclosing Party has no duty to protect information received from the Recipient.
4. Ideas and Feedback
Any idea, suggestion or design offered by the Recipient during discussions belongs to the Disclosing Party without payment.
5. Term
The duties in this Agreement are perpetual and irrevocable.
6. Non-Solicitation
The Recipient shall not work with any customer of the Disclosing Party for five years.
7. Damages
For any breach the Recipient shall pay Rs. 50,00,000 as liquidated damages, without proof of loss.
8. Remedies
The Disclosing Party may seek an injunction without notice and recover all legal costs from the Recipient.
9. Governing Law
This Agreement is governed by the laws of India, with courts in Delhi having jurisdiction.
""",
}

def sample_pdf(text):
    p = FPDF(); p.add_page(); p.set_font("Helvetica", size=11)
    p.multi_cell(0, 7, text, align="L")
    return bytes(p.output())
