Requirements in .env:
```
SECRET_KEY='SOME SECRET KEY'
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME='SOME.EMAIL@gmail.com'
MAIL_PASSWORD='SOME EMAIL PASSWORD'
MAIL_DEFAULT_SENDER='SOME.EMAIL@gmail.com'
VOTE_URL=http://SOME PRIVATE IP:5000/login
RECIPIENTS='COMMA-SEPARATED LIST OF EMAILS OF VOTERS'
```

For setup on systems that support bash, run:
`source ./startup.sh`
