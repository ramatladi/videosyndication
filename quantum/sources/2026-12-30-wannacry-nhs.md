# Fact file: WannaCry and the NHS (12 May 2017)

Every claim in the plans must be supported here. Checked 30 Dec 2026. "WHAT IF" and "WHAT TO DO" scenes are marked as such on screen.

## Primary sources
- **NAO**: National Audit Office, *Investigation: WannaCry cyber attack and the NHS*, HC 414, 27 Oct 2017, revised 25 Apr 2018. https://www.nao.org.uk/wp-content/uploads/2017/10/Investigation-WannaCry-cyber-attack-and-the-NHS.pdf (the web page still shows the older 81)
- **CIO**: W. Smart, NHS England / DHSC, *Lessons learned review of the WannaCry Ransomware Cyber Attack*, 1 Feb 2018. https://www.england.nhs.uk/wp-content/uploads/2018/02/lessons-learned-review-wannacry-ransomware-cyber-attack-cio-review.pdf
- **DHSC**: *Securing cyber resilience in health and care: progress update*, Oct 2018, section 6. https://www.gov.uk/government/publications/securing-cyber-resilience-in-health-and-care-october-2018-update
- **MS**: Microsoft Security Bulletin MS17-010, 14 Mar 2017. https://learn.microsoft.com/en-us/security-updates/securitybulletins/2017/ms17-010
- **CISA-A**: US-CERT/CISA Alert TA17-132A. https://www.cisa.gov/ncas/alerts/TA17-132A
- **CISA-G**: #StopRansomware Guide. https://www.cisa.gov/stopransomware/ransomware-guide
- **NIST**: SP 800-40 Rev. 4, *Guide to Enterprise Patch Management Planning*, Apr 2022. https://doi.org/10.6028/NIST.SP.800-40r4
- **ISO**: ISO/IEC 27001:2022 Annex A 5.9 (inventory of assets), 8.8 (management of technical vulnerabilities), 8.13 (information backup), 8.22 (segregation of networks), 5.24 (incident management planning)

## Confirmed facts
- Attack began the morning of Friday 12 May 2017; NHS England declared a major incident at 4 pm. (NAO, CIO)
- WannaCry affected more than 200,000 computers in at least 100 countries. (NAO)
- At least 80 of 236 trusts in England were affected: 34 infected and locked out of devices, 46 not infected but reporting disruption. (NAO as revised Apr 2018; the Oct 2017 edition said 81/37/44: do NOT use those)
- A further 603 primary care and other NHS organisations were infected, including 595 GP practices. (NAO)
- 6,912 cancelled appointments were recorded; NHS England estimated over 19,000 in total (19,494). (NAO)
- Five accident and emergency departments diverted patients to other hospitals. (NAO)
- No NHS organisation paid the ransom (NAO). NHS Digital believes no patient data were compromised or stolen. (NAO)
- Microsoft released the security update, rated critical, on 14 March 2017. (MS) 14 March to 12 May = 59 days.
- NHS Digital issued critical alerts in March and April 2017 asking organisations to patch. (NAO; the exact days differ between NAO and CIO, so only the months are used)
- All infected NHS organisations had unpatched or unsupported Windows systems. Most infected devices ran Windows 7: supported, but unpatched. Windows XP devices were a minority. (NAO, CIO)
- Whether or not they had patched, managing the firewalls facing the internet would have guarded organisations against infection. (NHS Digital, reported by NAO)
- Way in: likely an exposed, internet-facing file-sharing (SMB) port, not email phishing as first assumed. (CIO)
- It is ransomware that contains a worm, spreading through a flaw in Windows file sharing (SMB). (CISA-A, MS)
- Before 12 May 2017 NHS Digital had assessed 88 of 236 trusts on site; none passed. The Department had no formal way to check that organisations had acted on its warnings. (NAO)
- The Department had a response plan but had not tested it at a local level. (NAO)
- Many organisations could not use email, because they were infected or had shut it down as a precaution; staff shared information on personal mobiles, including WhatsApp. (NAO)
- On the evening of 12 May a cyber security researcher activated a kill switch, so WannaCry stopped locking devices; without it the attack could have caused more disruption. (NAO)
- Estimated cost: 92 million pounds (19m lost output, 73m IT). The department says it cannot be estimated with certainty. (DHSC)
- The head of the NAO called it relatively unsophisticated and preventable by following basic IT security best practice. (NAO)

- The March 2017 update covered supported Windows. Windows XP (about 5% of the NHS estate) got a public patch only after the attack began. (NAO para 2.6, CISA-A)
- Many trusts isolated devices or disconnected from networks to protect themselves. (NAO paras 1.4-1.5, CIO)

## Checked by an independent specialist, 30 Dec 2026
Pass after seven required fixes, all made: title, the XP gap, a judgment shown as fact (kill switch), an unfair chapter name, the email drill,
a ranking nobody made, and an average told as a certainty.

## What-if model
`spread_sim.py`, abstract dots and links, our own invention, 400 runs: see data/spread.json. 240 machines, 8 departments, 85% patched.
Average locked: nothing patched 240, patched about 10, patched and zoned about 4. Shown as "our simulation, not history".
