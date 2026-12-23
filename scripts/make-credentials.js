const fs = require('fs');

const user = process.env.SMTP_USER;
const password = process.env.SMTP_PASSWORD;

if (!user || !password) {
  console.error('Missing SMTP_USER or SMTP_PASSWORD secret');
  process.exit(1);
}

const credentials = [
  {
    id: 'gmailSmtpCred01',
    name: 'Gmail SMTP',
    type: 'smtp',
    data: {
      user,
      password,
      host: 'smtp.gmail.com',
      port: 465,
      secure: true,
      disableStartTls: false
    }
  }
];

fs.writeFileSync('data/credentials.json', JSON.stringify(credentials));
console.log('credentials.json generated');
