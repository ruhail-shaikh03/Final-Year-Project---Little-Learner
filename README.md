# Little-Learner  
## 🎙️ Interactive AI Academic Tutor for Children (Ages 3-7)

**Little-Learner** is an AI-powered academic tutor designed to enhance early childhood education in Pakistan. By leveraging speech recognition, interactive learning, and personalized AI-driven responses, the system provides an engaging educational experience for young children.

---

## 📌 Problem Statement  

Early childhood education in Pakistan faces several challenges, particularly for children aged **3-7 years old**.  
According to the **Pakistan Bureau of Statistics**, over **22 million** children in this age group either lack access to schools or receive inadequate early education. The key challenges include:  

- **🚸 High Student-to-Teacher Ratio** – A shortage of trained educators leads to limited personalized attention.  
- **📚 Lack of Age-Appropriate Learning Materials** – Existing resources are not engaging enough for effective early education.  
- **🎙️ Speech Recognition Challenges** – Most voice recognition technologies fail to understand the distinct speech patterns of young Pakistani children.  
- **🗣️ Linguistic Diversity** – The presence of multiple dialects makes it difficult to standardize digital learning tools.  

These challenges result in **gaps in language acquisition, numeracy skills, and cognitive development**. Addressing them is crucial for ensuring **quality education** and a strong academic foundation for future generations.

---

## 👨‍💻 Project Team  

| Name             | ID        |
|----------------|------------|
| Ruhail Rizwan  | 21I-2462  |
| Farhan Ahmad   | 21I-0600  |
| Muti Ur Rehman | 21I-0872  |

---

## 📑 Documentation  

📄 **Overleaf Project:** [View Documentation](https://www.overleaf.com/project/66ccd318c78077aa18badb7d)  

📋 **Data Collection Form:** [Submit Data](https://form.jotform.com/242675161393056)  

---

## 🛠️ Technologies Used  

- **🧠 AI & Machine Learning:** Fine-tuned **Whisper** model for speech recognition.  
- **🎤 Voice Processing:** **Voice Activity Detection (VAD)** used to detect when a child is speaking.  
- **📡 Intent Classification:** Non-AI-based intent classifier for accurate response mapping.  
- **🌐 Web Application:** Built using **Django** (backend) with **HTML, CSS, and JavaScript** (frontend).  
- **📊 Data Collection:** Collected voice samples by visiting schools and recording real-world interactions.  


# Ensure that the Python virtual environment is properly set up.

# 🛠️ Demo Setup Guide  

Follow these steps to set up and run the **Whisper Demo**.

---

## 1️⃣ Install Dependencies  

Ensure you have **Python** installed on your system. Then, install the required dependencies using:  

```sh
pip install -r requirements.txt
```
## 1️⃣ Run the demo
```sh
python whisper_demo.py
```

# 🚀 Django App Setup Guide (PyCharm)

Follow these steps to set up and run the **Little Learner Django App** in **PyCharm**.

---

## ✅ Prerequisites  

Ensure you have the following installed before proceeding:  
- **PyCharm** (Professional or Community Edition)  
- **Python** (Recommended: Python 3.8+)  
- **XAMPP** (For MySQL Database)  

---

## 🔧 Step-by-Step Setup  

### 1️⃣ Install XAMPP  
Download and install **XAMPP** from the official website:  
🔗 [XAMPP Download](https://www.apachefriends.org/download.html)

### 2️⃣ Start XAMPP & Create Database  
- Open **XAMPP** and start **Apache** & **MySQL** services.  
- Open **phpMyAdmin** by navigating to:  
  `http://localhost/phpmyadmin`
- Create a **new database** named **`littlelearner`**.  

---

### 3️⃣ Open the Project in PyCharm  
- Open **PyCharm** and navigate to the **LittleLearner** project folder.  
- Ensure that the Python virtual environment is properly set up.

---

### 4️⃣ Install Dependencies  
Inside the **LittleLearner** folder, open the terminal and run:  

```sh
pip install -r requirements.txt
```

### 5️⃣ Run Migrations
```sh
python manage.py makemigrations
python manage.py migrate
```

### 6️⃣ Start the Django Development Server
```sh
python manage.py runserver
```


