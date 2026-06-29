# V-GPT Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Run Setup (One Time Only)

Double-click `setup.bat` or run in terminal:
```bash
setup.bat
```

This will:
- Install Python dependencies
- Install Node.js dependencies
- Create necessary directories

### Step 2: Start Backend

Double-click `start-backend.bat` or run:
```bash
cd backend
python app.py
```

You should see:
```
Starting V-GPT Backend Server...
Backend running on http://localhost:5000
```

### Step 3: Start Frontend (New Terminal)

Double-click `start-frontend.bat` or run:
```bash
cd frontend
npm start
```

Your browser will automatically open to `http://localhost:3000`

## 🎯 First Login

### As Admin (Recommended First)
1. Click "Admin Login" at the bottom of the login page
2. Use credentials:
   - **Email**: `admin@vgpt.local`
   - **Password**: `admin123`
3. Add some Q&A pairs from the dashboard

### As Student
1. Click "Register here" on the login page
2. Fill in your details:
   - Email: any valid email format
   - Department: select your department
   - Password: minimum 6 characters
3. Start chatting!

## 💡 Quick Tips

- **Add Q&A First**: Login as admin and add some Q&A pairs before testing student chat
- **Test Questions**: Try asking similar questions to test the semantic search
- **Feedback**: Always provide feedback (👍/👎) to help improve the system
- **Duplicate Detection**: The system prevents duplicate questions automatically

## 🛑 Troubleshooting

**Backend won't start?**
- Make sure Python 3.8+ is installed: `python --version`
- Install dependencies: `pip install -r requirements.txt`

**Frontend won't start?**
- Make sure Node.js is installed: `node --version`
- Delete `frontend/node_modules` and run `npm install` again

**Database errors?**
- Delete the `data/` folder - it will be recreated automatically

## 📚 Full Documentation

See `README.md` for complete documentation, architecture details, and advanced configuration.

---

**Ready to go!** 🎉

