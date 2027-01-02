---
name: outreach-mastery
description: Complete cold outreach system for AI automation services targeting agencies and service businesses. Use when (1) Building targeted lead lists, (2) Setting up email infrastructure from scratch, (3) Crafting personalized outreach messages, (4) Conducting manual outreach to land first clients, (5) Scaling with automation, (6) Following up with prospects, (7) Testing messaging angles, (8) Optimizing campaigns, (9) Troubleshooting deliverability issues. Covers Apollo.io lead generation, email warming, manual 4-pillar framework, LinkedIn outreach, cold calling, and campaign optimization.
---

# Outreach Mastery

Complete cold outreach system for landing AI automation clients through personalized, high-converting messaging.

## Quick Reference

- **Lead Generation**: Use Apollo.io with verified emails, decision-maker titles, 11-50 employee sweet spot
- **Email Templates**: See references/templates.md for all message frameworks and follow-up sequences
- **Outreach Examples**: See references/examples.md for 50+ proven examples across 10 angles and multiple industries
- **Infrastructure Setup**: 3-4 weeks email warming required before outreach
- **Manual Outreach**: 15-30% reply rate, 10-20 messages/day, land first 2-3 clients before automation

## Core Principles

### 1. Personalization Matters
Generic templates fail due to market competition. Show research:
- Reference specific content (LinkedIn posts, website, achievements)
- Identify problems they're NOT solving
- Demonstrate care beyond basic personalization

### 2. Quality Over Quantity
- Focus builds good reputation
- Bad quality → burned domain → spam folder
- Use subdomains for cold outreach to protect main domain

### 3. Problem-Solving Focus
Don't pitch generic services. Solve specific problems:
- Clear problem articulation
- Regular English, not jargon
- Show impact with examples from their industry

### 4. Email Structure (4-Pillar Framework)

**Subject Line:** Curiosity over clarity
- "Quick question about [Business Name]"
- "[First Name], [Their Name]"
- Avoid salesy language

**Personalized First Line:** Show research
- Reference recent post/achievement
- Specific observation about their business

**Problem/Opportunity:** Identify pain point
- "Most [industry] struggle with X..."
- "How much time does your team spend on Y?"

**Social Proof:** (if you have it)
- Case studies with numbers
- "Built system for [Client] that [specific result]"
- If no proof, use "research angle" instead

**Soft CTA:** Low pressure
- "If this sounds useful, let's connect"
- "Would it be worth a chat?"
- Never "Book a call now!"

### 5. Follow-Up Critical
- 80% of deals after 5+ touchpoints
- Follow up 2-3 times minimum
- Wait 3-4 days between follow-ups
- Sound human, not robotic

## Lead Generation System

### Universal Principle (All Tools)
1. Define ICP filters
2. Search/filter for matches
3. Collect contact info (name, email, phone, LinkedIn)
4. Verify quality (80%+ match required)
5. Organize in spreadsheet
6. Track outreach status

### Methods Overview

**Manual (5-10 leads/hour)**
- Google Maps, LinkedIn, Instagram
- Deep personalization possible
- Good for first clients

**Automated Google Search (100s leads/minutes)**
- n8n workflow
- Requires technical setup

**Apollo.io (RECOMMENDED)**
- 200M+ verified contacts
- Advanced filtering
- Best for scale

### Apollo.io Essential Filters

**Must-Have Filters:**
- Email Status: Verified only
- Job Titles: Manager, Partner, Director, C-Suite, Owner
- Management Level: Founder, C-Suite, Owner, Partner, VP
- Company Employee Count: 11-50 (sweet spot)
- Location: USA/UK/Australia (purchasing power)
- Company Headcount Status: Known

**Advanced Filtering:**
- Industry Keywords: Use Claude AI to generate
- "Include All" vs "Include Any" strategy
- Exclude Keywords: Critical for quality (exclude software/SaaS/consultants when targeting service businesses)
- Technologies: Target specific tech stacks
- Job Postings: Companies hiring for roles AI can replace

**Quality Check (20-minute rule):**
Review first 50-100 companies before export:
- 80%+ must match ICP
- Verified emails
- Decision-maker titles
- Appropriate company size
- Aligned industry keywords

**Export & Clean:**
Keep columns: Name, Email, Job Title, Company, Website, LinkedIn, Phone
Add tracking: Personalization Note, Date Contacted, Outreach Status, Response Status, Notes

**Campaign Testing:**
- Create batch campaigns (500 contacts each)
- Test different keyword combinations
- Track performance after 3 weeks

## Email Infrastructure Setup

**Total Time:** ~2 hours active, 3-4 weeks waiting
**Monthly Cost:** $36-46/inbox

### Step 1: Purchase Domain (15 mins)
- Registrars: Namecheap, GoDaddy, Cloudflare
- Use business name, .com preferred
- Skip upsells

### Step 2: Google Workspace (20 mins)
- Professional email (@yourbusiness.com)
- Business Starter: $6/month
- Better deliverability vs Gmail

### Step 3: Create Subdomains (CRITICAL) (10 mins)
- Main domain: Important emails, website
- Subdomains: mail.yourbusiness.com, outreach.yourbusiness.com
- Protection: Subdomain spam doesn't affect main
- NEVER cold outreach from main domain

### Step 4: Authentication Records (15 mins)
1. **SPF**: `v=spf1 include:_spf.google.com ~all`
2. **DKIM**: Generate in Google Workspace, add TXT record
3. **DMARC**: `v=DMARC1; p=none; rua=mailto:hello@yourbusiness.com`
4. Verify all records

### Step 5: Email Warming Tool (~30 mins)
**Recommended:** Instantly.ai, Lemlist, Warmbox ($20-40/month)
- Connect via Google Workspace
- Enable warm-up
- Daily ramp-up: Gradual
- Max 40-50/day after full warm-up
- Reply rate target: 30-40%

### Step 6: Warming Schedule (NON-NEGOTIABLE)

**Week 1:** 5-10 emails/day
- Plain text only
- No tracking/links/images/signatures

**Week 2:** 10-20 emails/day
- Maintain consistency

**Week 3:** 20-40 emails/day
- Can start 50/50 mix with real prospects
- Still personal, no templates

**Week 4:** 40-60 emails/day
- Can enable tracking (sparingly)
- Minimal links
- Templates allowed
- Professional signature

**Week 5-7:** 60-100/day max
- Full outreach
- Maintain personalization

### Key Metrics to Monitor (Weekly)

- **Email Reputation Score:** 80-100 (90+ excellent, <70 STOP)
- **Deliverability Rate:** 98%+ (<95% = list quality issue)
- **Bounce Rate:** <2% (>5% = STOP, clean list)
- **Spam Complaint Rate:** <0.1% (>0.5% = STOP, messaging wrong)
- **Reply Rate:** 15-30% during warm-up, 5-10% during real outreach

### Common Mistakes
- Starting cold outreach immediately (warm 3-4 weeks first)
- Using main domain for cold outreach
- Skipping authentication
- Rushing warm-up
- Not monitoring metrics
- Poor list quality

## Manual Outreach Framework

**Why Manual First:**
- 15-30% reply rate (vs 5-10% automated)
- Better rapport
- Learn what works
- First clients fast (2-3 from 10-20/day for 30 days)

### The 3 Outreach Angles

**Angle 1: With Social Proof (Best)**
Use when you have case studies, testimonials, real results
See references/templates.md for full template

**Angle 2: Without Social Proof**
Use "Research Call" angle when still figuring out offer
See references/templates.md for full template

**Angle 3: Research Call (Highest Reply Rate)**
Genuine curiosity, no pitch, just research
See references/templates.md for full template

### Channel Strategies

**LinkedIn Outreach:** Shorter format than email (see references/templates.md)
**Cold Calling:** Script in references/templates.md
**Walking Into Businesses:** Local outreach script in references/templates.md
**Power of Video:** 3-min structure, 10x results (see references/templates.md)

### Step-by-Step Process

**Day 1: Build List**
- Export 100 leads from Apollo
- Pick 10 to start

**Day 2-3: Research & Personalize (10 leads/day)**
- LinkedIn (last 3-5 posts)
- Website (services, about)
- Recent news/achievements
- Specific problems not solving
- Write personalization note (3-5 mins/lead)

**Day 4-5: Write & Send Messages**
- Use 4-Pillar Framework
- Choose angle based on situation
- Customize first line with personalization
- Send via LinkedIn/email/call
- Goal: 10/day

**Day 6-7: Follow Up**
- 2-3 times before giving up
- Wait 3-4 days between
- See references/templates.md for follow-up templates

**Day 8-30: Repeat Daily**
- Research 10 new leads (30-50 mins)
- Send 10 personalized outreaches (60-90 mins)
- Follow up with 5-10 previous (20-30 mins)
- Total: 2-3 hours/day

**After 30 Days Expected:**
- 300 outreaches sent
- 600-900 total touchpoints
- 45-90 replies (15-30% rate)
- 2-5 calls booked
- 1-3 deals closed

## Key Metrics

**Messages Sent:** 10-20/day manual
**Reply Rate:** 15-30% manual (good), 5-10% acceptable
**Positive Reply Rate:** 5-10% good
**Calls Booked:** 50-70% of positive replies
**Deals Closed:** 1-2 from 100 messages

## Testing & Optimization

Test different:
- Angles (social proof vs research call)
- Niches (track reply rates)
- Personalization methods (LinkedIn posts vs website problems)
- Video vs no video (50 messages each)

## Scaling to Automation

### When to Move to Automation

Ready when:
✅ Emails warmed for 2-3 weeks minimum
✅ Closed 2-3 clients (social proof)
✅ Know what messaging works (tested angles)
✅ Spending 3+ hours/day manual (too much time)
✅ Have budget ($100-300/month for tools)

What changes:
- Volume up (50-200/day vs 10-20)
- Personalization down (general vs deep)
- Reply rate drops (5-10% vs 15-30%)
- Total replies up (volume compensates)

### Automation Tools Stack

**Email Automation:** Instantly.ai ($30-100/month)
- 3-email sequence automation
- Campaign analytics
- Reply detection
- A/B testing capabilities

**Video Personalization:** SendSpark ($50-150/month)
- Dynamic video creation
- Personalized backgrounds
- Batch generation
- Integration with Instantly.ai

**Video Sales Letters (VSL):** Loom (free) or SendSpark (paid)
- 2-3 minute sales videos
- Problem → Solution → CTA structure
- Personalized hooks

### Complete Automation Guide

For complete step-by-step automation setup including:
- Instantly.ai campaign building (3-email sequence framework)
- VSL (Video Sales Letter) script templates
- SendSpark dynamic video personalization
- SendSpark + Instantly.ai integration workflow
- Campaign optimization and A/B testing
- Troubleshooting common issues

**See: references/automation.md**

### Quick Automation Overview

**Instantly.ai 3-Email Sequence:**
1. **Email 1 (Day 0):** The Offer - NO LINKS, text-only, under 100 words
2. **Email 2 (Day 3):** The Value/Video - Add video link, 2-3 min max
3. **Email 3 (Day 7):** The Breakup - Creates urgency, highest reply rate

**SendSpark Integration:**
- Create 2-part video (dynamic intro + offer/social proof)
- Upload leads to SendSpark
- Generate personalized videos
- Export video links CSV
- Map to Instantly.ai as custom variable
- Use {{video_link}} in Email 2

**Campaign Metrics to Monitor:**
- Delivery Rate: 95%+ (emails reaching inboxes)
- Open Rate: 40-60% (subject line working)
- Reply Rate: 5-10% (messaging resonating)
- Positive Reply Rate: 1-3% (people interested)
- Bounce Rate: <5% (lead list clean)

## Advanced Tips

**Pattern Interrupt:** Voice note, physical letter, gift, tag in helpful post
**Mutual Connection Hack:** "Saw we're both connected to [Name]..."
**Content First Strategy:** Create value → Share publicly → Send to leads → Build relationship → Pitch
**Referral Ask:** If "not interested": "Know anyone in [industry] who might benefit?"

## Common Mistakes

- Not personalizing enough (spend 3-5 mins researching)
- Writing too much (under 100 words)
- Being too pushy (use soft CTAs)
- Not following up (80% deals after 5+ touchpoints)
- Pitching too early (build rapport first)

## Tools & Resources

**Lead Generation:** Apollo.io (primary), Google Maps, LinkedIn Sales Navigator
**Email Infrastructure:** Google Workspace, Namecheap/GoDaddy, Instantly.ai
**Outreach:** Loom/Sendspark (video), LinkedIn, Cal.com (scheduling)
**Organization:** Google Sheets, Airtable
**Automation:** n8n workflows (advanced)

## Critical Reminders

1. Start manual before automating
2. Warm emails 3-4 weeks minimum
3. Use subdomains for cold outreach
4. Quality over quantity always
5. Personalize deeply
6. Follow up 2-3 times minimum
7. Track metrics weekly
8. Test multiple angles

---

For complete email templates, scripts, and follow-up sequences, see **references/templates.md**
For 50+ proven outreach examples across all angles, see **references/examples.md**
