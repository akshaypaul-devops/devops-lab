# 🔐 HSM Secure Signing API (PKCS11)

A production-style HSM-backed signing service using PKCS#11, SoftHSM, and Docker.  
This project demonstrates secure cryptographic signing using an HSM abstraction, designed to be portable to enterprise HSM solutions like AWS CloudHSM or Thales.

---

## 🚀 Features

- HSM-based RSA signing via PKCS#11  
- SoftHSM-backed secure key storage  
- Dockerized deployment  
- API key based authentication  
- Signature verification workflow  
- Health endpoint for monitoring  
- Non-root container execution  
- Environment-based configuration  

---

## 🧠 Architecture

Client → Flask API → PKCS#11 → HSM (SoftHSM)

---

## ⚠️ Security Notice

- SoftHSM is used for development and testing only.  
- Replace with hardware-backed HSM (CloudHSM / Thales / Utimaco) in production.  
- Do NOT expose this API directly to the internet without TLS, authentication, and rate limiting.  

---

## 🔧 Setup

### 1. Clone the repository

```bash
git clone https://github.com/akshaypaul-devops/devops-lab.git
cd devops-lab
```

---

### 2. Create `.env` file

```bash
API_KEY=your-api-key-here
HSM_PIN=your-secure-pin
PKCS11_LIB_PATH=/usr/lib/softhsm/libsofthsm2.so
SOFTHSM2_CONF=/etc/softhsm2.conf
```

---

### 3. Build and run the container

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

---

## 📡 API Usage

### 🔑 Sign Data

```bash
curl -H "x-api-key: your-api-key-here" \
"http://127.0.0.1:5001/sign?data=hello"
```

---

## 🧪 End-to-End Testing

### 1. Initialize SoftHSM token

```bash
docker exec -it hsm-api softhsm2-util --init-token --free \
--label "my-token" --pin your-secure-pin --so-pin your-secure-pin
```

---

### 2. Generate key pair inside HSM

```bash
docker exec -it hsm-api pkcs11-tool \
--module /usr/lib/softhsm/libsofthsm2.so \
--login --pin your-secure-pin \
--keypairgen --key-type rsa:2048 \
--id 01 --label signing-key
```

---

### 3. Call signing API

```bash
curl -H "x-api-key: your-api-key-here" \
"http://127.0.0.1:5001/sign?data=hello" > response.json
```

---

### 4. Extract signature

```bash
jq -r .signature response.json | xxd -r -p > sig.bin
```

---

### 5. Extract public key

```bash
docker exec -it hsm-api pkcs11-tool \
--module /usr/lib/softhsm/libsofthsm2.so \
--read-object --type pubkey --id 01 > pubkey.der

openssl rsa -pubin -inform DER -in pubkey.der -out pubkey.pem
```

---

### 6. Verify signature

```bash
openssl pkeyutl -verifyrecover \
-pubin -inkey pubkey.pem \
-in sig.bin
```

Expected output:

```
hello
```

---

## 🔒 Security Considerations

- Secrets managed via `.env` (never committed)  
- Use strong PINs and rotate regularly  
- HSM private keys never leave secure storage  
- Token storage isolated via mounted volume  
- Container runs as non-root user  
- Container started with read-only filesystem  
- Linux capabilities dropped (`--cap-drop ALL`)  
- Avoid logging sensitive data (PIN, keys, payloads)  
- Implement rate limiting before production use  
- Use TLS termination (Nginx / Load Balancer)  

---

## 🏗️ Production Considerations

- Replace SoftHSM with enterprise HSM  
- Integrate with Vault / AWS Secrets Manager  
- Enable HTTPS (TLS)  
- Add WAF / API Gateway  
- Centralized logging (ELK / Prometheus / Grafana)  
- Kubernetes deployment with security policies  
- Use mTLS or OAuth/JWT for authentication  

---

## 🎯 Key Highlight

PKCS#11-compliant design enables seamless migration from SoftHSM to real HSMs without code changes.

---

## 👨‍💻 Author

Akshay Paul  
DevOps / Platform / Site Reliability Engineer  
