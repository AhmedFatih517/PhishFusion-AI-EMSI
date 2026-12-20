"""Fictitious, safely inert TRAINING DEMO only - not a scientific dataset."""
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
SAFE=['Project meeting at 10 tomorrow. Please bring the report and the slides.', 'Your train ticket receipt is attached. Thank you for your booking.', 'Dear team, the semester project deadline is Friday at 5 PM.', 'Thank you for submitting your assignment to the course portal.', 'The cafeteria menu for next week is available in the shared folder.', 'Your appointment is scheduled for Monday afternoon with the team.', 'Please find the updated monthly agenda and meeting minutes.', 'The software release notes are attached for your information.', 'I sent you the class notes from yesterday. Best regards.', 'The design meeting has moved to the conference room.']
BAD=['URGENT your account is suspended. Verify password immediately at the link.', 'Security alert: confirm your login credentials now or lose access.', 'Your bank account has been locked. Update password within one hour.', 'Immediate action required, enter the one time code to validate your account.', 'Final notice: account disabled. Click to recover your profile and reset password.', 'Verify your banking details or your profile will be permanently blocked.', 'Act now and confirm your security credentials to avoid suspension.', 'Your cloud account expires today. Login immediately to validate access.', 'Suspicious transaction. Urgent security check and password required.', 'We blocked the account. Restore access by verifying your login information.']
BENIGN_URLS=['https://www.university.example/courses/schedule','https://docs.example.org/project/meeting','https://portal.example.edu/grades/overview','https://news.example.org/articles/update','https://library.example.edu/catalog/search','https://events.example.com/conference/program','https://www.example.org/about/contact','https://help.example.org/support/faq','https://team.example.com/wiki/notes','https://status.example.net/incident/history']
BAD_URLS=['http://198.51.100.12/login/verify/account','http://secure-verify-login.example.net/auth/confirm-password','http://account-security-update.example.net/login/bank/verify','http://192.0.2.15/update/payment/urgent','https://verify-account-bank.example.net/confirm/password','http://login.verify-alert.example.net/signin/identity','https://xn--securit-exemple-7kb.example/verify/login','http://secure-check.example.net:8080/login/verify','https://account-login-verify.example.net/reset/password','http://www.example.net@198.51.100.22/verify/login']

def create_demo_files():
    data=ROOT/'data'; data.mkdir(exist_ok=True)
    emails=[]; urls=[]; paired=[]
    for i in range(120):
        safe=SAFE[i%len(SAFE)]+f' Reference task {i}, group {i%8}, thank you.'
        bad=BAD[i%len(BAD)]+f' Request ticket {i}, case {i%7}, act today.'
        suffix_good=['',f'?id={i}',f'?ref={i}',f'?sort={i}'][i%4]
        suffix_bad=['',f'?session={i}',f'?ref={i}',f'?code={i}'][i%4]
        good_url=BENIGN_URLS[i%len(BENIGN_URLS)]+suffix_good
        bad_url=BAD_URLS[i%len(BAD_URLS)]+suffix_bad
        emails += [{'text':safe,'label':'legitimate'},{'text':bad,'label':'phishing'}]
        urls += [{'url':good_url,'label':'benign'},{'url':bad_url,'label':'phishing'}]
        paired += [{'text':safe,'url':good_url,'label':'legitimate'}, {'text':bad,'url':bad_url,'label':'phishing'}]
    pd.DataFrame(emails).to_csv(data/'emails_demo.csv',index=False)
    pd.DataFrame(urls).to_csv(data/'urls_demo.csv',index=False)
    pd.DataFrame(paired).to_csv(data/'paired_demo.csv',index=False)
    return data/'emails_demo.csv',data/'urls_demo.csv',data/'paired_demo.csv'
