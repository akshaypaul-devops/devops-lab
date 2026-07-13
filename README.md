🔐 HSM Secure Signing API (PKCS#11) — DevSecOps Pipeline

A production style, security first cryptographic signing service using PKCS#11, SoftHSM, Docker, and a complete DevSecOps pipeline with AWS integration.

This project demonstrates how to design, secure, and deliver an HSM-backed signing service from development to cloud-ready deployment.

###

🚀 Key Highlights

* HSM-based RSA signing via PKCS#11
* SoftHSM-backed secure key storage (development only)
* Dockerized and hardened container runtime
* CI/CD pipeline with security enforcement
* Container vulnerability scanning (Trivy)
* AWS ECR integration (artifact registry)
* Rate limiting and API key authentication
* Production-ready architecture design (extensible to real HSM)

###

🧠 Architecture

Client → API (Flask) → PKCS#11 → HSM (SoftHSM)
CI/CD → Docker → Trivy → AWS ECR

###

⚠️ Security Notice

* SoftHSM is used strictly for development and testing.
* This service is **not intended for direct public exposure**.
* Production deployment must include:

  * TLS (HTTPS)
  * Multi level Strong authentication (JWT / mTLS)
  * API Gateway / WAF
  * Secrets management

###

🔧 Local Setup

1. Clone repository

```bash
git clone https://github.com/akshaypaul-devops/devops-lab.git
cd devops-lab
```

###

2. Create `.env`

```bash
API_KEY=<REPLACE_ME>
HSM_PIN=<REPLACE_ME>
PKCS11_LIB_PATH=/usr/lib/softhsm/libsofthsm2.so
SOFTHSM2_CONF=/etc/softhsm2.conf
```

> Never commit `.env` files or real credentials.

###

3. Build and run

```bash
docker build -t hsm-secure-api .

docker run -d \
  --env-file .env \
  -p 127.0.0.1:5001:5000 \
  --name hsm-api \
  -v ~/hsm-data:/tmp/softhsm \
  -v ~/.config/softhsm2/softhsm2.conf:/etc/softhsm2.conf \
  --read-only \
  --cap-drop ALL \
  hsm-secure-api
```

###

📡 API Usage

```bash
curl -H "x-api-key: <REPLACE_ME>" \
"http://127.0.0.1:5001/sign?data=hello"
```

###

 🧪 End-to-End Testing

Initialize token:

```bash
docker exec -it hsm-api softhsm2-util --init-token --free \
--label "my-token" --pin <REPLACE_ME> --so-pin <REPLACE_ME>
```

Generate key:

```bash
docker exec -it hsm-api pkcs11-tool \
--module /usr/lib/softhsm/libsofthsm2.so \
--login --pin <REPLACE_ME> \
--keypairgen --key-type rsa:2048 \
--id 01 --label signing-key
```

Verify signature:

```bash
jq -r .signature response.json | xxd -r -p > sig.bin
openssl pkeyutl -verifyrecover -pubin -inkey pubkey.pem -in sig.bin
```

###

⚙️ CI/CD Pipeline

Implemented using GitHub Actions.

Pipeline stages:

1. Code checkout
2. Dependency installation
3. Test execution
4. Docker image build
5. Security scan (Trivy)
6. Push image to AWS ECR

###

🔐 DevSecOps Features

* Container vulnerability scanning with Trivy
* Security gate (fails on critical vulnerabilities)
* Non-root container execution
* Read-only filesystem
* Dropped Linux capabilities
* No sensitive data logging
* Localhost-only binding

###

☁️ AWS Integration

Container images are pushed to:

👉 Amazon ECR

This enables:

* Versioned image storage
* Deployment readiness
* Integration with ECS / Kubernetes

###

🔒 Security Considerations

* Secrets are environment-specific and not committed
* Strong API keys and HSM PINs required
* Private keys never leave HSM
* Rate limiting prevents abuse
* TLS and API Gateway recommended for production
* Secrets should be managed using Vault or AWS Secrets Manager
* Encryption must be done at application level for some cases(16-Byte IV)

###

🏗️ Production Roadmap

* Replace SoftHSM with enterprise HSM (CloudHSM / Thales)
* Add TLS termination (Nginx / ALB)
* Implement JWT / OAuth authentication
* Deploy via ECS or Kubernetes
* Add observability (Prometheus / Grafana / ELK)
* Integrate Secrets Manager
* Implement key rotation

###

🎯 Key Insight

The system is PKCS#11-compliant, enabling seamless migration from development HSM (SoftHSM) to enterprise hardware HSM without application changes.

----------------------------------------------

👨‍💻 Author

Akshay Paul
DevOps | Platform Engineering | Site Reliability Engineering
