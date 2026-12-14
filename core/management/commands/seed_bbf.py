"""Load Bright Bangladesh Forum's existing content (from brightbangladeshforum.org).

    python manage.py seed_bbf            # load content and download images
    python manage.py seed_bbf --reset    # wipe seeded content first
    python manage.py seed_bbf --no-download   # keep images as links to the old site
"""
import os
import re
import ssl
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone

from careers.models import Opportunity
from core.models import (FAQ, WorkArea, CoreValue, HeroSlide, Milestone, Page, Partner,
                         Registration, SiteSettings, Stat, Strategy, Testimonial)
from gallery.models import Album, Photo
from news.models import Category, Post
from projects.models import Project

U = "https://brightbangladeshforum.org/wp-content/uploads/"

SETTINGS = dict(
    name="Bright Bangladesh Forum",
    name_bn="ব্রাইট বাংলাদেশ ফোরাম",
    short_name="BBF",
    tagline="A peaceful society where people live happy, healthy and dignified lives — free from discrimination, violence and poverty.",
    founded_year=2001,
    hero_title="A brighter Bangladesh, built one community at a time.",
    hero_text="Since 2001 we have worked beside slum women, working children, fisher families, persons with disabilities and the urban poor of Chattogram — so they can claim their rights and shape their own futures.",
    hero_image_url=U + "2024/08/WhatsApp-Image-2024-03-27-at-11.42.02-PM-1300x560.jpeg",
    about_short="Bright Bangladesh Forum is a voluntary, non-governmental development organisation in Chattogram, working with more than half a million people on poverty reduction and human rights.",
    vision="A peaceful society where people live happy, healthy and dignified lives, free from discrimination, violence and poverty.",
    mission="To empower disadvantaged and marginalised people to claim their human and legal rights and meet their basic needs, through social transformation, capacity building, advocacy, innovation and research.",
    address="154/F, A. S. M Jeddah Complex (3rd Floor)\nHafez Nagar, East Bakalia\nChattogram 4000, Bangladesh",
    phone="+88-031-2555901",
    phone_alt="+88-031-2555902",
    email="info@brightbangladeshforum.org",
    email_alt="bbf_bd@yahoo.com",
    map_embed_url="https://maps.google.com/maps?q=East%20Bakalia%2C%20Chattogram%2C%20Bangladesh&z=15&output=embed",
    office_hours="Sunday – Thursday, 9:00 am – 5:00 pm",
    donate_text="Your support funds work that government and donors often cannot reach: emergency help for a family in crisis, school fees for a working child, assistive devices for a person with a disability, or a legal aid session for a woman facing violence.\n\nTo give, partner with us, or fund a specific project, contact our office and we will send you a proposal and full financial reports.",
    bank_details="Contact our office on +88-031-2555901 or info@brightbangladeshforum.org for bank and mobile-banking details. Bright Bangladesh Forum is registered with the NGO Affairs Bureau (No. 1829).",
    footer_text="A voluntary development organisation working with marginalised communities in Chattogram since 2001.",
    meta_description="Bright Bangladesh Forum (BBF) is a Chattogram-based NGO working since 2001 on women's rights, child rights, disability inclusion, health and good governance.",
)

STATS = [
    (500, "k+", "people reached through our programs since 2001"),
    (35, "", "projects with government, UN and international partners"),
    (1000, "+", "community volunteers across Chattogram"),
    (25, "", "years in Chattogram's communities"),
]

STRATEGIES = [
    ("Economic and legal empowerment of disadvantaged women", "women",
     "Helping women access justice and their legal entitlements to reduce violence, and building their economic standing through groups, training, and financial and technical support.",
     "Improve women's access to justice and legal entitlements to reduce violence against them\nStrengthen women's economic position by organising them into groups\nProvide training, financial and technical support for income generation",
     "ESO JAGI\nBabu Barta for Slums (BBS)\nWomen's sustainable socio-economic development\nA collective drive for women's empowerment\nEFCCC"),
    ("Development and social empowerment of children", "child",
     "Protecting children, moving them out of hazardous work, opening school doors for out-of-school and working children, and building networks that push for child-protective policy.",
     "Strengthen child protection systems\nWithdraw children from hazardous work\nExpand education for out-of-school and working children\nPromote children's basic rights\nBuild advocacy networks for child-protective policies",
     "JAGORON\nCASE\nEAQIP\nCARD\nLet Children Speak\nOut of School Children Program"),
    ("Support for democratic governance", "vote",
     "Building civil society capacity, increasing citizens' — especially marginalised groups' — participation in elections, and pushing for transparent, accountable local government.",
     "Build the capacity of civil society organisations\nIncrease citizen participation in elections, especially of marginalised groups\nImprove access to public information\nPromote transparency and accountability in local government",
     "Training for rural journalists on election reporting\nSUSHIL Project\nInter-University Anti-Terrorism Law Clinic"),
    ("Rights and dignity of persons with disabilities", "access",
     "Organising persons with disabilities into a united platform, supporting disability-inclusive livelihoods, and providing information, referral and assistive devices.",
     "Build organisational capacity and a unified platform for rights\nSupport disability-inclusive economic development\nProvide social and legal support through information, referral and assistive devices",
     "DIPASI\nSEED\nRehabilitation of Persons with Disability"),
    ("Access to maternal, child and reproductive health care", "health",
     "Expanding maternal and child health care, reproductive and family-planning services for women and adolescent girls, and reducing HIV/AIDS risk among young people and garment workers.",
     "Expand preventive and curative maternal and child health care\nImprove reproductive health and family-planning services for women and adolescent girls\nReduce HIV/AIDS and STI risk among garment workers and young people\nSupport public-health research",
     "Babu Barta for Slums\nYouth clubs for reproductive health\nHIV/AIDS prevention among young people\nWorkplace HIV prevention in garment factories"),
]

VALUES = [
    ("National independence", "We uphold the spirit of Bangladesh's independence in everything we do."),
    ("Respect for every person", "Everyone is treated with dignity, whatever their religion, caste, ethnicity, class or ability."),
    ("Gender responsiveness", "Women and girls shape and lead our programs, not just take part in them."),
    ("Transparency and accountability", "We answer to the communities we serve, to our members and to our donors."),
    ("Community participation", "Communities decide priorities; we bring skills, resources and connections."),
]

REGISTRATIONS = [
    ("Department of Youth Development", "Ctg-197", "28 October 2002"),
    ("NGO Affairs Bureau", "1829", "7 May 2003"),
    ("Department of Social Services", "Ctg-3010/11", "20 July 2011"),
]

MILESTONES = [
    ("2001", "BBF is founded", "On 2 January 2001 a group of social workers in Chattogram formally establish Bright Bangladesh Forum."),
    ("2002", "Registered with the Department of Youth Development", "Registration Ctg-197."),
    ("2003", "NGO Affairs Bureau registration and first youth program", "Registration No. 1829 allows foreign-funded work; youth clubs begin advocacy on reproductive health, gender and HIV/AIDS."),
    ("2006", "Child rights programs scale up", "CARD with Save the Children Australia and HIV prevention among young people with GFATM partners."),
    ("2011", "Registered with the Department of Social Services", "Registration Ctg-3010/11."),
    ("2014", "Disability and maternal-health programs", "SEED with REHASWISS and Babu Barta for Slums with the U.S. Office of Global Women's Issues."),
    ("2016", "Five-year strategic plan", "Work is organised around five strategic areas for 2016–2020."),
    ("2023", "New generation of projects", "DIPASI for persons with disabilities and SUSHIL with the European Union and civil society partners."),
]

PARTNERS = [
    ("Department of Youth Development", "http://www.dyd.gov.bd/", "2017/05/bangladesh-govt.jpg", "donor"),
    ("European Union", "https://european-union.europa.eu/", "2024/11/EU.png", "donor"),
    ("UNICEF", "https://www.unicef.org/bangladesh/", "2024/11/Picture1.png", "donor"),
    ("USAID", "", "2024/11/USAID.png", "donor"),
    ("UK aid", "https://www.gov.uk/government/organisations/department-for-international-development", "2017/05/UKAID-Logo.png", "donor"),
    ("Oxfam in Bangladesh", "https://bangladesh.oxfam.org/", "2024/11/Oxfam_logo_vertical.svg_-4.png", "partner"),
    ("Save the Children", "http://www.savethechildren.org", "2017/05/4.jpg", "partner"),
    ("World Vision", "https://www.worldvision.org/", "2017/05/10.jpg", "partner"),
    ("ActionAid", "http://www.actionaid.org/", "2017/05/9.jpg", "partner"),
    ("Manusher Jonno Foundation", "http://www.manusherjonno.org/", "2017/05/5.jpg", "donor"),
    ("IREX", "https://www.irex.org/", "2017/05/8.jpg", "donor"),
    ("NGO Forum for Public Health", "http://www.ngof.org/", "2017/05/6.jpg", "partner"),
    ("UCEP Bangladesh", "http://www.ucepbd.org/", "2017/05/3-1.jpg", "partner"),
    ("ILCU Foundation", "http://ilcufoundation.ie/", "2017/05/2.jpg", "donor"),
    ("MIVA aiding mobility", "http://www.miva.ch/startseite/", "2017/05/1-1.jpg", "donor"),
    ("Rehaswiss", "http://en.rehaswiss.ch/", "2017/05/Rehaswiss.png", "donor"),
    ("Aparajeyo Bangladesh", "https://www.aparajeyo.org/", "2017/05/aparajeyo-bangladesh.png", "partner"),
    ("Community Legal Services", "http://communitylegalservice.org/", "2017/05/CLS-Logo.jpg", "partner"),
    ("YPSA", "http://www.ypsa.org/", "2017/05/YPSA.png", "partner"),
    ("Start Fund Bangladesh", "", "2024/11/Start-Fund.png", "donor"),
    ("Bureau of Non-Formal Education", "", "2024/11/BNFE.jpeg", "donor"),
    ("ADAB", "", "2024/11/Picture3.png", "network"),
    ("U.S. Office of Global Women's Issues", "", "2024/11/Women_US-2.png", "donor"),
    ("World Peace Ethics Club", "", "2024/11/World-Peace-Ethics-Club.png", "network"),
]

# (title, short, status, theme, summary, start, end, start_year, funder, location, beneficiaries, count, image, objectives)
PROJECTS = [
    ("Disable Peoples Advancement through Self-Help Group Initiatives", "DIPASI", "current", "disability",
     "Empowering persons with disabilities socially and economically through self-employment and access to the social entitlements they are owed.",
     "April 2023", "March 2028", 2023, "REHASWISS, Switzerland", "Chattogram City Corporation and surrounding peri-urban areas",
     "3,725 persons with disabilities and family members", 3725, "2024/11/WhatsApp-Image-2024-12-29-at-4.21.36-PM-2-750x350.jpeg",
     "Raise awareness and organise persons with disabilities into self-help groups\nProvide skills training matched to local markets\nRun a financial support scheme for small businesses\nLink members to legal aid and government safety-net services"),
    ("Supporting the unity and sustainability of civil society organisations to uphold human rights, national integrity and the rule of law in Bangladesh", "SUSHIL", "current", "governance",
     "Strengthening the unity and sustainability of civil society organisations in Chattogram so they can defend human rights and the rule of law.",
     "January 2023", "December 2026", 2023, "European Union; co-funded by ActionAid Bangladesh and BRAC University Centre for Peace & Justice",
     "Chattogram City Corporation", "1,500 people through 28 active CSOs", 1500, "2026/09/Picture2-750x350.jpg", ""),
    ("Advance Program for Improved Lifestyle of the Urban Poor", "APILUP", "current", "livelihood",
     "Women and girls organising against violence, access to sexual and reproductive health services, youth-led humanitarian response, urban livelihoods and youth leadership.",
     "January 2021", "December 2025", 2021, "ActionAid Bangladesh (Local Rights Program)",
     "Ward 19 (South Bakalia) and Ward 35 (Bakshirhat), Chattogram City Corporation", "6,000 people", 6000,
     "2025/09/WhatsApp-Image-2025-09-30-at-3.00.02-PM-750x350.jpeg",
     "Organise women and girls against violence and harmful practices\nImprove access to sexual and reproductive health services\nBuild youth-led humanitarian response\nStrengthen urban livelihoods\nImprove youth access to public services and employment\nDevelop youth and children's leadership"),
    ("Out of School Children Program", "OOSC", "current", "children",
     "A second-chance primary education program using a flexible, non-formal system for out-of-school children aged 8 to 14.",
     "January 2021", "December 2024", 2021, "Bureau of Non-Formal Education (Ministry of Primary and Mass Education), through Dhaka Ahsania Mission",
     "Wards 4, 24, 25, 27, 29, 30, 31, 33 and 35, Chattogram City Corporation", "2,400 drop-out and never-enrolled students", 2400,
     "2024/11/Picture1-750x350.jpg", ""),
    ("Empowerment of Fisherwomen in Coastal Chattogram & Cox's Bazar", "EFCCC", "current", "women",
     "Empowering marginalised women working in fisher communities and the coastal fishery sector to claim their rights and legal entitlements.",
     "October 2022", "March 2024", 2022, "Oxfam in Bangladesh; European Union", "Chattogram and Cox's Bazar",
     "1,680 people (about 1,000 direct, across four sites)", 1680, "2024/07/WhatsApp-Image-2024-02-28-at-7.13.12-PM-750x350.jpeg", ""),
    # completed
    ("Advocacy for Reproductive Health, Gender, HIV/AIDS through Youth Clubs", "", "previous", "health",
     "Awareness campaigns on HIV/AIDS prevention, reproductive health and gender for young people, run through youth clubs.",
     "January 2003", "December 2005", 2003, "Department of Youth Development (Ministry of Youth and Sports), funded by UNFPA",
     "Chattogram City", "1,050 young people", 1050, "2017/05/IMG_20170108_0003-750x350.jpg", ""),
    ("Let Children Speak Project", "", "previous", "children",
     "Child advocacy forums that brought children's own voices into policy, to end child abuse and discrimination.",
     "July 2004", "December 2011", 2004, "UCEP-Bangladesh, Manusher Jonno Foundation, DFID",
     "Chattogram (Wards 16, 17) and Khurushkul, Cox's Bazar", "360 children and 360 women", 720,
     "2017/05/384666_2589233382768_326381959_n-1-750x350.jpg", ""),
    ("Rehabilitation of Persons with Disability", "", "previous", "disability",
     "Skills training, financial support and marketing help so persons with disabilities could earn their own living.",
     "January 2004", "December 2013", 2004, "REHASWISS, Switzerland", "Chattogram City Corporation",
     "1,500 persons with disabilities", 1500, "2017/05/DSC02102-750x350.jpg", ""),
    ("Child Access to Rights through Development", "CARD", "previous", "children",
     "Building a child-friendly society in Chattogram where children's rights are protected.",
     "July 2006", "December 2010", 2006, "Save the Children Australia", "Ward 18, East Bakalia, Chattogram",
     "2,250 children", 2250, "2017/05/@Case-2-750x350.jpg", ""),
    ("Prevention of HIV/AIDS among Young People in Bangladesh", "", "previous", "health",
     "Peer educators trained to prevent HIV/AIDS among young people aged 10 to 24.",
     "June 2006", "December 2010", 2006, "GFATM, Save the Children USA, HASAB, YPSA", "Chattogram City Corporation",
     "3,000 young people", 3000, "2017/05/Pic-LSE-GFATM-902-750x350.jpg", ""),
    ("A Collective Drive to Engender the Process of Women's Empowerment", "", "previous", "women",
     "Strengthening partner organisations and promoting gender equality and women's economic empowerment.",
     "July 2006", "June 2008", 2006, "USHA and Manusher Jonno Foundation", "Chattogram City Corporation",
     "1,500 adolescents and women", 1500, "", ""),
    ("Capacity Building Training to Rural Journalists on Report Writing on Election Issues", "", "previous", "governance",
     "Training local journalists to report better on election issues.",
     "January 2007", "June 2007", 2007, "IREX, USA", "Chattogram, Rangamati, Khagrachari, Bandarban and Cox's Bazar",
     "120 journalists", 120, "", ""),
    ("Primary Prevention of HIV/AIDS Risk Reduction through Workplace Interventions in Garment Industries", "", "previous", "health",
     "Workplace peer education and awareness to reduce HIV risk among garment workers.",
     "April 2008", "December 2008", 2008, "GFATM, Save the Children USA, HASAB, YPSA, SKUS", "Chattogram",
     "3,300 garment workers", 3300, "2017/05/bbf0006-750x350.jpg", ""),
    ("Empowerment of Women through Sustainable Socio-economic Development", "", "previous", "women",
     "Training, income-generating activities and group finance that increased women's role in the local economy and leadership.",
     "April 2008", "March 2010", 2008, "ActionAid Bangladesh", "Patiya Upazila, Chattogram",
     "420 women and adolescent girls", 420, "", ""),
    ("Children's Action for Social Empowerment", "CASE", "previous", "children",
     "Child-friendly conditions and access to health, education and rights for disadvantaged and working children.",
     "April 2009", "March 2013", 2009, "Manusher Jonno Foundation", "Chattogram City Corporation, Wards 17, 19 and 35",
     "95,975 children", 95975, "2017/05/@Case-4-750x350.jpg", ""),
    ("Education Access & Quality Improvement Programme", "EAQIP", "previous", "children",
     "Better access to and quality of primary schooling through child-friendly classrooms and community involvement.",
     "January 2011", "December 2011", 2011, "Save the Children Australia", "Ward 18, East Bakalia, Chattogram",
     "36,820 primary students in 122 schools", 36820, "", ""),
    ("Economic Empowerment of Fisherman Community", "EEFC", "previous", "livelihood",
     "Alternative income training and a fishermen's cooperative credit union to make fishing households more secure.",
     "September 2012", "August 2013", 2012, "ILCU Foundation, Ireland", "Juldha Union, Patiya, Chattogram",
     "100 members from 50 families", 100, "", ""),
    ("Empowerment of Working Children to Enjoy their Rights", "JAGORON", "previous", "children",
     "Preventing the exploitation of child labour and protecting the rights of working children.",
     "December 2012", "November 2015", 2012, "Save the Children", "Chattogram City Corporation, Wards 7, 8, 17, 29 and 35",
     "1,500 working children", 1500, "2017/05/RCLP-@-published-Wall-Paper-by-Ctg.-DC-1-750x350.jpg", ""),
    ("Establish Slum-women's Obtainment of Justice Adopting Grassroots Initiatives", "ESO JAGI", "previous", "women",
     "Better access to legal rights, mediation and protection from violence for women living in Chattogram's slums.",
     "January 2013", "March 2017", 2013, "Maxwell Stamp PLC, UK aid", "Six wards of Chattogram City Corporation",
     "About 2,672 women, 4,000 men and 6,000 adolescent girls", 12672, "2017/05/EJ-1--600x350.jpg", ""),
    ("Socio-Economic Empowerment for Persons with Disabilities", "SEED", "previous", "disability",
     "Self-employment, financial support, and legal and social rights for persons with disabilities. Phase 1 ran 2014–2018 and phase 2 from 2019 to 2023.",
     "January 2014", "March 2023", 2014, "REHASWISS, Switzerland", "Urban and peri-urban Chattogram",
     "250 direct beneficiaries (about 2,500 indirect)", 2750, "2017/05/SEED-11-750x350.jpg", ""),
    ("An Inclusive Approach to Empowering Working Children", "", "previous", "children",
     "Helping working children leave hazardous work through education, awareness and economic support to parents.",
     "April 2014", "March 2017", 2014, "World Vision Bangladesh", "Chattogram City Corporation, Wards 18 and 19",
     "3,500 children and 3,500 parents", 7000, "2017/05/RCLP-2-750x350.jpg", ""),
    ("Babu Barta for Slums", "BBS", "previous", "health",
     "Better maternal and child health care for slum women, through information, skills and stronger links to health services.",
     "August 2014", "July 2016", 2014, "Office of Global Women's Issues, U.S. Department of State", "Six wards of Chattogram City Corporation",
     "2,400 pregnant women and 2,400 family members", 4800, "2017/05/Babu-Barta-BBF-4.JPG-1-600x350.jpg", ""),
    ("Improved Institutional Responses to Children and Youth in Contact/Conflict with the Law", "IRCCL", "previous", "children",
     "Stronger juvenile justice, child welfare desks and legal representation for children in conflict with the law.",
     "January 2016", "December 2019", 2016, "European Union, led by Aparajeyo Bangladesh", "Chattogram",
     "4,547 children overall (572 in Chattogram district)", 572, "2017/05/@IRCCL-4-750x350.jpg", ""),
]

HIGHLIGHTS = [
    ("Inter-University Anti-Terrorism Law Clinic — Chattogram", "Mock-trial workshops, seven fact scripts and seven mock trials that built law students' understanding of Bangladesh's anti-terrorism legal framework.", "2024/10/WhatsApp-Image-2024-10-02-at-3.35.07-PM-1300x560.jpeg", "/news/inter-university-anti-terrorism-law-clinic-chattogram/"),
    ("Local Rights Program — APILUP", "Women, girls and young people in South Bakalia and Bakshirhat organising for safety, health services and decent work.", "2024/08/WhatsApp-Image-2025-09-30-at-3.00.02-PM-1-1280x560.jpeg", "/projects/apilup/"),
    ("Fisherwomen in coastal Chattogram & Cox's Bazar", "Marginalised women in the fishery sector learning their rights and legal entitlements.", "2024/08/WhatsApp-Image-2024-03-27-at-11.42.02-PM-1300x560.jpeg", "/projects/efccc/"),
    ("Out of School Children Program", "A second chance at primary school for 2,400 children in nine city wards.", "2024/08/WhatsApp-Image-2024-11-04-at-12.55.55-PM.jpeg", "/projects/oosc/"),
]

POSTS = [
    ("Inter-University Anti-Terrorism Law Clinic held in Chattogram", "news", "Events", datetime(2024, 10, 3, 10), "Sohail Uddoza",
     "Law students from universities across Chattogram took part in mock-trial workshops on Bangladesh's anti-terrorism legal framework.",
     "<p>Bright Bangladesh Forum organised the Inter-University Anti-Terrorism Law Clinic in Chattogram, bringing together law students from several universities.</p>"
     "<h3>What took place</h3><ul><li>Two mock-trial workshops</li><li>A meeting to develop fact scripts</li><li>Seven case facts and seven mock trials</li><li>A closing and awards ceremony</li></ul>"
     "<h3>Why it matters</h3><p>The clinic built law students' skills and confidence in applying Bangladesh's anti-terrorism laws. Participants are expected to use what they learned to raise awareness and help build a more tolerant society.</p>",
     "2024/10/WhatsApp-Image-2024-10-02-at-3.35.07-PM-750x350.jpeg", "inter-university-anti-terrorism-law-clinic-chattogram"),
    ("ESO JAGI: research findings shared at press conference", "press", "News", datetime(2017, 6, 3, 10), "Sohail Uddoza",
     "BBF shared research findings from the ESO JAGI project on slum women's access to justice at a press conference.",
     "<p>Bright Bangladesh Forum held a press conference to share research findings from the <strong>Establish Slum-women's Obtainment of Justice Adopting Grassroots Initiatives (ESO JAGI)</strong> project.</p><p>The project worked in six wards of Chattogram City Corporation to improve slum women's access to legal rights, mediation and protection from violence, with support from UK aid through Maxwell Stamp PLC.</p>",
     "2017/06/15942510_1857568287835573_257384292_n-750x350.jpg", ""),
    ("BBF Chief Executive receives the BEACON Award", "news", "News", datetime(2017, 5, 26, 10), "BBF",
     "The Chief Executive of Bright Bangladesh Forum received a BEACON Award in recognition of work on slum women's access to justice.",
     "<p>The Chief Executive of Bright Bangladesh Forum received a BEACON Award, recognising the organisation's work through the ESO JAGI project to help women in Chattogram's slums obtain justice through grassroots initiatives.</p>",
     "2017/05/17426125_10210941719131619_4209068783074734624_n-1-750x350.jpg", ""),
    ("SEED: economic empowerment for persons with disabilities", "story", "Stories", datetime(2017, 5, 24, 10), "BBF",
     "Through the SEED project, persons with disabilities in Chattogram started small businesses and claimed their social rights.",
     "<p>The <strong>Socio-Economic Empowerment for Persons with Disabilities (SEED)</strong> project, supported by REHASWISS, Switzerland, helped persons with disabilities in urban and peri-urban Chattogram become self-employed through training and financial support, and connected them with legal and social services.</p>",
     "2017/05/DSC_9053-750x350.jpg", ""),
    ("Babu Barta for Slums: safer pregnancies in Chattogram's slums", "story", "Stories", datetime(2017, 5, 24, 9), "BBF",
     "Building the skills, knowledge and connections of slum women and their families so pregnant women get better care.",
     "<p>Babu Barta for Slums aimed to empower disadvantaged women living in slums, and their wider communities, by building their skills, education and access to information and services.</p><p>The goal was better care for pregnant women — helping to reduce infant and maternal deaths in six wards of Chattogram City Corporation.</p>",
     "2017/05/babu-barta-2-750x350.jpg", ""),
    ("Eid reunion of BBF staff and volunteers", "event", "Events", datetime(2017, 7, 5, 10), "Sohail Uddoza",
     "Staff, volunteers and well-wishers of Bright Bangladesh Forum came together for an Eid reunion.",
     "<p>Staff, volunteers and well-wishers of Bright Bangladesh Forum came together for an Eid reunion at the Chattogram office.</p>", "", ""),
]

ALBUMS = [
    ("Field work across Chattogram", "Recent activities from our ongoing projects.", date(2025, 9, 30), [
        ("2025/09/WhatsApp-Image-2025-09-30-at-3.00.02-PM-750x350.jpeg", "APILUP — Local Rights Program"),
        ("2024/08/WhatsApp-Image-2024-03-27-at-11.42.02-PM-1300x560.jpeg", "Community session"),
        ("2024/08/WhatsApp-Image-2024-11-04-at-12.55.55-PM.jpeg", "Out of School Children Program"),
        ("2024/11/WhatsApp-Image-2024-12-29-at-4.21.36-PM-2-750x350.jpeg", "DIPASI self-help group"),
        ("2024/07/WhatsApp-Image-2024-02-28-at-7.13.12-PM-750x350.jpeg", "EFCCC — fisherwomen"),
        ("2024/10/WhatsApp-Image-2024-10-02-at-3.35.07-PM-750x350.jpeg", "Anti-Terrorism Law Clinic"),
        ("2024/11/Picture1-750x350.jpg", "Learning centre"),
        ("2026/09/Picture2-750x350.jpg", "SUSHIL — civil society"),
    ]),
    ("Children's rights programs", "JAGORON, CASE, CARD and our work with working children.", date(2015, 11, 1), [
        ("2017/05/RCLP-@-published-Wall-Paper-by-Ctg.-DC-1-750x350.jpg", "JAGORON wall paper published with the Deputy Commissioner"),
        ("2017/05/@Case-4-750x350.jpg", "CASE — children's action"),
        ("2017/05/@Case-2-750x350.jpg", "CARD"),
        ("2017/05/RCLP-2-750x350.jpg", "Working children"),
        ("2017/05/384666_2589233382768_326381959_n-1-750x350.jpg", "Let Children Speak"),
        ("2017/05/@IRCCL-4-750x350.jpg", "Children in contact with the law"),
    ]),
    ("Women, health and disability", "Babu Barta, ESO JAGI, SEED and HIV prevention.", date(2017, 5, 24), [
        ("2017/05/babu-barta-2-750x350.jpg", "Babu Barta for Slums"),
        ("2017/05/Babu-Barta-BBF-4.JPG-1-600x350.jpg", "Babu Barta courtyard session"),
        ("2017/05/EJ-1--600x350.jpg", "ESO JAGI"),
        ("2017/05/SEED-11-750x350.jpg", "SEED"),
        ("2017/05/DSC02102-750x350.jpg", "Rehabilitation of persons with disability"),
        ("2017/05/Pic-LSE-GFATM-902-750x350.jpg", "HIV prevention among young people"),
        ("2017/05/bbf0006-750x350.jpg", "Garment workers' awareness session"),
        ("2017/05/IMG_20170108_0003-750x350.jpg", "Youth club"),
    ]),
]

TESTIMONIALS = [
    ("Gitasree Ghosh", "", "Bright Bangladesh Forum works for a peaceful society where people can live happy, healthy and dignified lives — free from discrimination, violence and poverty.", "2017/05/Gitasree-Ghosh-225x225.jpg"),
    ("Utpal Barua", "", "Bright Bangladesh Forum is a voluntary development organisation working for a peaceful society where people live happy, healthy and dignified lives, free from discrimination, violence and poverty.", "2017/05/Utpal-Barua-225x225.jpg"),
]

def _fill(obj, **values):
    """Set *_bn fields that are still empty; never overwrite edits made in the dashboard."""
    changed = []
    for k, v in values.items():
        if v and not getattr(obj, k, ""):
            setattr(obj, k, v)
            changed.append(k)
    if changed:
        type(obj).objects.filter(pk=obj.pk).update(**{k: getattr(obj, k) for k in changed})
    return len(changed)


def apply_bangla():
    from . import _bn_content as B
    from projects.models import ProjectPhoto  # noqa
    n = 0
    n += _fill(SiteSettings.load(), **B.SETTINGS_BN)
    for o in Stat.objects.all():
        n += _fill(o, label_bn=B.STATS_BN.get(o.label, ""))
    for o in Strategy.objects.all():
        v = B.STRATEGIES_BN.get(o.title)
        if v:
            n += _fill(o, title_bn=v[0], summary_bn=v[1], objectives_bn=v[2], related_projects_bn=v[3])
    for o in CoreValue.objects.all():
        v = B.VALUES_BN.get(o.title)
        if v:
            n += _fill(o, title_bn=v[0], text_bn=v[1])
    for o in Registration.objects.all():
        v = B.REG_BN.get(o.number)
        if v:
            n += _fill(o, authority_bn=v[0], date_bn=v[1])
    for o in Milestone.objects.all():
        v = B.MILESTONES_BN.get(o.title)
        if v:
            n += _fill(o, title_bn=v[0], text_bn=v[1])
    for o in Partner.objects.all():
        n += _fill(o, name_bn=B.PARTNERS_BN.get(o.name, ""))
    for o in Testimonial.objects.all():
        v = B.TESTIMONIALS_BN.get(o.name)
        if v:
            n += _fill(o, name_bn=v[0], quote_bn=v[1])
    for o in Project.objects.all():
        v = B.PROJECTS_BN.get(o.title)
        if not v:
            continue
        title, summary, funder, loc, ben, objectives = v
        body = f"<p>{summary}</p><p><strong>কর্মএলাকা:</strong> {loc}।<br><strong>অর্থায়নে:</strong> {funder}।<br><strong>উপকারভোগী:</strong> {ben}।</p>"
        n += _fill(o, title_bn=title, summary_bn=summary, funder_bn=funder, location_bn=loc, beneficiaries_bn=ben,
                   objectives_bn=objectives, body_bn=body,
                   start_label_bn=B.bn_date_text(o.start_label), end_label_bn=B.bn_date_text(o.end_label))
    for o in HeroSlide.objects.all():
        v = B.HIGHLIGHTS_BN.get(o.title)
        if v:
            n += _fill(o, title_bn=v[0], caption_bn=v[1])
    for o in Category.objects.all():
        n += _fill(o, name_bn=B.CATEGORIES_BN.get(o.name, ""))
    for o in Post.objects.all():
        v = B.POSTS_BN.get(o.title)
        if v:
            n += _fill(o, title_bn=v[0], excerpt_bn=v[1], body_bn=v[2],
                       author_bn={"Sohail Uddoza": "সোহেল উদ্দোজা", "BBF": "বিবিএফ"}.get(o.author, ""))
    for o in Album.objects.all():
        v = B.ALBUMS_BN.get(o.title)
        if v:
            n += _fill(o, title_bn=v[0], description_bn=v[1])
    for o in Photo.objects.all():
        n += _fill(o, caption_bn=B.CAPTIONS_BN.get(o.caption, ""))
    for o in Page.objects.all():
        v = B.PAGES_BN.get(o.slug)
        if v:
            n += _fill(o, title_bn=v[0], subtitle_bn=v[1], body_bn=v[2])
    return n


def apply_v3():
    """Working areas, FAQs and extra pages — created once, never overwritten."""
    from . import _v3_content as V
    n = 0
    if not WorkArea.objects.exists():
        for i, a in enumerate(V.AREAS):
            WorkArea.objects.create(order=i, **a)
            n += 1
    if not FAQ.objects.exists():
        for i, (q, a, qb, ab) in enumerate(V.FAQS):
            FAQ.objects.create(question=q, answer=a, question_bn=qb, answer_bn=ab, order=i)
            n += 1
    for pg in V.PAGES:
        if not Page.objects.filter(slug=pg["slug"]).exists():
            Page.objects.create(**pg)
            n += 1
    Page.objects.filter(slug="reports", title="Annual reports & policies").update(menu="", show_in_footer=False)
    return n


SIZE_RE = re.compile(r"-\d+x\d+(?=\.\w+$)")


def _ssl_context():
    try:
        import certifi  # macOS python.org builds lack system certificates
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


SSL_CTX = _ssl_context()


def fetch(url):
    """Download an image; try the full-size original first, then the given size."""
    candidates = []
    orig = SIZE_RE.sub("", url)
    if orig != url:
        candidates.append(orig)
    candidates.append(url)
    for u in candidates:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (BBF site importer)"})
            with urllib.request.urlopen(req, timeout=25, context=SSL_CTX) as r:
                data = r.read()
                if len(data) > 1500 and (r.headers.get("Content-Type", "").startswith("image") or data[:4] in (b"\xff\xd8\xff\xe0", b"\x89PNG")):
                    return data
        except Exception:
            continue
    return None


class Command(BaseCommand):
    help = "Load Bright Bangladesh Forum content from the old website."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete existing content first.")
        parser.add_argument("--no-download", action="store_true", help="Do not download images; link to the old site.")
        parser.add_argument("--images", action="store_true", help="Only retry downloading images that are still remote.")

    def handle(self, *args, **opts):
        if opts["images"]:
            self.download_images()
            return
        if opts["reset"]:
            for m in (Project, Post, Category, Album, HeroSlide, Stat, Strategy, CoreValue, Registration,
                      Milestone, Partner, Testimonial, Page, Opportunity, FAQ, WorkArea):
                m.objects.all().delete()
        elif Project.objects.exists():
            created = apply_v3()
            if created:
                self.stdout.write(self.style.SUCCESS(f"Added {created} new items (working areas, FAQs, pages)."))
                if not opts["no_download"]:
                    self.download_images()
            n = apply_bangla()
            if n:
                self.stdout.write(self.style.SUCCESS(f"Added Bangla text to {n} fields."))
            self.stdout.write("Content already loaded — kept as it is.")
            return

        s = SiteSettings.load()
        for k, v in SETTINGS.items():
            setattr(s, k, v)
        s.save()

        for i, (v, suf, label) in enumerate(STATS):
            Stat.objects.create(value=v, suffix=suf, label=label, order=i)
        for i, (t, icon, summ, obj, pr) in enumerate(STRATEGIES):
            Strategy.objects.create(title=t, icon=icon, summary=summ, objectives=obj, related_projects=pr, order=i)
        for i, (t, txt) in enumerate(VALUES):
            CoreValue.objects.create(title=t, text=txt, order=i)
        for i, (a, n, d) in enumerate(REGISTRATIONS):
            Registration.objects.create(authority=a, number=n, date=d, order=i)
        for i, (y, t, txt) in enumerate(MILESTONES):
            Milestone.objects.create(year=y, title=t, text=txt, order=i)
        for i, (n, w, img, kind) in enumerate(PARTNERS):
            Partner.objects.create(name=n, website=w, image_url=U + img, kind=kind, order=i)
        for i, (n, role, q, img) in enumerate(TESTIMONIALS):
            Testimonial.objects.create(name=n, role=role, quote=q, image_url=U + img, order=i)

        for i, row in enumerate(PROJECTS):
            (title, short, status, theme, summary, start, end, sy, funder, loc, ben, cnt, img, objectives) = row
            verb = ("works", "is supported by", "aims to reach") if status == "current" else ("worked", "was supported by", "reached")
            body = (f"<p>{summary}</p>"
                    f"<p>The project {verb[0]} in {loc}. It {verb[1]} {funder}, and {verb[2]} {ben}.</p>")
            p = Project(title=title, short_name=short, status=status, theme=theme, summary=summary, body=body,
                        objectives=objectives, start_label=start, end_label=end, start_year=sy, funder=funder,
                        location=loc, beneficiaries=ben, beneficiary_count=cnt,
                        image_url=(U + img) if img else "", order=i if status == "current" else 100 + i,
                        is_featured=status == "current")
            if short:
                p.slug = short.lower().replace(" ", "-")
            p.save()

        for i, (t, cap, img, link) in enumerate(HIGHLIGHTS):
            HeroSlide.objects.create(title=t, caption=cap, image_url=U + img, link=link, order=i)

        cats = {}
        for (title, kind, cat, when, author, excerpt, body, img, slug) in POSTS:
            if cat not in cats:
                cats[cat] = Category.objects.get_or_create(name=cat)[0]
            post = Post(title=title, kind=kind, category=cats[cat], excerpt=excerpt, body=body, author=author,
                        published=timezone.make_aware(when), image_url=(U + img) if img else "")
            if slug:
                post.slug = slug
            post.save()

        for i, (t, d, dt, photos) in enumerate(ALBUMS):
            a = Album.objects.create(title=t, description=d, date=dt, order=i)
            for j, (img, cap) in enumerate(photos):
                Photo.objects.create(album=a, image_url=U + img, caption=cap, order=j)


        apply_v3()
        apply_bangla()
        self.stdout.write(self.style.SUCCESS("Content loaded (English + বাংলা)."))
        if not opts["no_download"]:
            self.download_images()

    def download_images(self):
        from django.apps import apps
        targets = []
        for model in apps.get_models():
            if hasattr(model, "image_url") and hasattr(model, "image"):
                for obj in model.objects.exclude(image_url="").filter(image=""):
                    targets.append(obj)
        settings_obj = SiteSettings.load()
        self.stdout.write(f"Downloading {len(targets) + 1} images from the old website (this can take a minute)…")

        def work(obj):
            return obj, fetch(obj.image_url)

        ok = 0
        with ThreadPoolExecutor(max_workers=8) as ex:
            for obj, data in ex.map(work, targets):
                if data:
                    name = os.path.basename(SIZE_RE.sub("", obj.image_url.split("?")[0]))[:90] or "image.jpg"
                    obj.image.save(name, ContentFile(data), save=False)
                    obj.save(update_fields=["image"])
                    ok += 1
        if settings_obj.hero_image_url and not settings_obj.hero_image:
            data = fetch(settings_obj.hero_image_url)
            if data:
                settings_obj.hero_image.save("hero.jpg", ContentFile(data), save=True)
                ok += 1
        missing = len(targets) + 1 - ok
        self.stdout.write(self.style.SUCCESS(f"Saved {ok} images locally."))
        if missing:
            self.stdout.write(self.style.WARNING(
                f"{missing} images could not be downloaded; the site links to them on the old website instead. "
                "Retry any time with: python manage.py seed_bbf --images"))
