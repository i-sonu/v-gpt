# V-GPT Testing Guide

## 🧪 How to Test the Application

Follow this guide to thoroughly test all features of V-GPT.

## Prerequisites

1. Complete setup: Run `setup.bat`
2. Start backend: Run `start-backend.bat`
3. Start frontend: Run `start-frontend.bat`
4. Browser should open to `http://localhost:3000`

## Test Scenario 1: Admin Setup (5 minutes)

### 1.1 Admin Login
1. Click "Admin Login" at bottom of page
2. Enter credentials:
   - Email: `admin@vgpt.local`
   - Password: `admin123`
3. Click "Sign In as Admin"
4. ✅ **Expected**: Redirected to admin dashboard

### 1.2 View Dashboard
1. Check the Overview tab
2. ✅ **Expected**: See 4 stat cards (all zeros initially)
3. ✅ **Expected**: See empty charts

### 1.3 Add Q&A Pairs
Click "+ Add New Q&A" and add these test questions:

**Q&A #1**
- Question: "What is the minimum attendance requirement?"
- Answer: "Students must maintain at least 75% attendance in each course to be eligible for exams."
- Department: "Computer Science"
- Tags: "attendance, exams, eligibility"

**Q&A #2**
- Question: "How do I submit a medical certificate?"
- Answer: "Medical certificates must be submitted to the HOD within 3 days of absence. Submit originals to the department office during working hours (9 AM - 5 PM)."
- Department: "Computer Science"
- Tags: "medical, attendance, documents"

**Q&A #3**
- Question: "What is the exam passing criteria?"
- Answer: "Students must score at least 40% in internal assessment and 40% in end-semester exams, with a combined minimum of 50% to pass a course."
- Department: "Computer Science"
- Tags: "exams, grading, passing"

**Q&A #4**
- Question: "Can I apply for exam revaluation?"
- Answer: "Yes, students can apply for revaluation within 7 days of result declaration. Fill the revaluation form available at the exam office and pay the prescribed fee of ₹500 per subject."
- Department: "Computer Science"
- Tags: "exams, revaluation, results"

4. ✅ **Expected**: Each Q&A is created successfully
5. ✅ **Expected**: Q&A appears in the list
6. Navigate to Overview tab
7. ✅ **Expected**: "Total Q&A" stat shows 4

### 1.4 Test Duplicate Detection
1. Try to add the same question again: "What is the minimum attendance requirement?"
2. ✅ **Expected**: Error message showing duplicate detected

### 1.5 Edit Q&A
1. Click "Edit" on any Q&A
2. Modify the answer slightly
3. Click "Update"
4. ✅ **Expected**: Q&A updated successfully

## Test Scenario 2: Student Registration & Chat (10 minutes)

### 2.1 Register Student
1. Logout from admin (or open incognito window)
2. Click "Register here" on login page
3. Fill in:
   - Email: `student1@college.edu`
   - Department: "Computer Science"
   - Password: `test123`
   - Confirm Password: `test123`
4. Click "Create Account"
5. ✅ **Expected**: Redirected to chat interface

### 2.2 Test Exact Match
1. Ask: "What is the minimum attendance requirement?"
2. ✅ **Expected**: 
   - Get the attendance answer
   - Confidence: 90-100%
   - Response in <2 seconds

### 2.3 Test Semantic Match
1. Ask: "What's the attendance rule?"
2. ✅ **Expected**: 
   - Get the same attendance answer
   - Confidence: 80-95%
3. Ask: "How much attendance do I need?"
4. ✅ **Expected**: Same answer, high confidence

### 2.4 Test Different Questions
Ask these questions one by one:

**Test #1**: "How to submit medical certificate?"
✅ **Expected**: Medical certificate submission instructions

**Test #2**: "What marks do I need to pass?"
✅ **Expected**: Passing criteria answer

**Test #3**: "Can I get my exam rechecked?"
✅ **Expected**: Revaluation information

### 2.5 Test Unanswered Query
1. Ask: "What is the hostel fee?"
2. ✅ **Expected**: 
   - Fallback message: "I couldn't find a specific answer..."
   - Low or no confidence score

### 2.6 Test Feedback System
1. For helpful answer, click 👍 "Yes"
2. ✅ **Expected**: "Feedback recorded - Helpful"
3. For unhelpful answer, click 👎 "No"
4. ✅ **Expected**: "Feedback recorded - Not helpful"

## Test Scenario 3: Admin Analytics (5 minutes)

### 3.1 Check Dashboard Stats
1. Login as admin again
2. Go to Overview tab
3. ✅ **Expected**: 
   - Total Q&A: 4
   - Total Queries: 6-8 (from student testing)
   - Helpful Rate: Based on your feedback
   - Some queries in charts

### 3.2 Review Unanswered
1. Click "Unanswered" tab
2. ✅ **Expected**: See "What is the hostel fee?" query
3. Note the low confidence score

### 3.3 Review Not Helpful
1. Click "Not Helpful" tab
2. ✅ **Expected**: See any query you marked as not helpful

### 3.4 View Analytics
1. Click "Analytics" tab
2. ✅ **Expected**: 
   - Feedback pie chart
   - Performance metrics table
   - All numbers match dashboard

## Test Scenario 4: Advanced Admin Features (5 minutes)

### 4.1 Search Q&A
1. Go to "Q&A Management" tab
2. Type "attendance" in search box
3. ✅ **Expected**: See only attendance-related Q&A

### 4.2 Delete Q&A
1. Click "Delete" on any Q&A
2. Confirm deletion
3. ✅ **Expected**: Q&A removed from list
4. Check Overview tab
5. ✅ **Expected**: Total Q&A count decreased

### 4.3 Department Filtering
1. Add a Q&A with different department (e.g., "Mechanical")
2. Register new student with Mechanical department
3. Login as that student
4. Ask questions
5. ✅ **Expected**: Only get answers from Mechanical department

## Test Scenario 5: Error Handling (3 minutes)

### 5.1 Test Invalid Login
1. Logout
2. Try login with wrong password
3. ✅ **Expected**: "Invalid email or password" error

### 5.2 Test Validation
1. Try registration with:
   - Password < 6 characters
   - ✅ **Expected**: Error message
   - Mismatched passwords
   - ✅ **Expected**: Error message

### 5.3 Test Empty Query
1. Login as student
2. Try to submit empty question
3. ✅ **Expected**: Button disabled or error

## Test Scenario 6: Optional - Ollama Integration (If Installed)

### 6.1 Setup Ollama
1. Install Ollama from https://ollama.ai
2. Run: `ollama pull mistral`
3. Ensure Ollama is running

### 6.2 Test Rephrasing
1. Ask any question as student
2. ✅ **Expected**: Answer should be more conversational than original
3. Original: "Students must maintain at least 75%..."
4. Rephrased: "Sure! You need to maintain at least 75%..."

### 6.3 Test Fallback
1. Stop Ollama service
2. Ask a question
3. ✅ **Expected**: Still get answer (without rephrasing)
4. No errors or crashes

## Performance Testing

### Response Time
1. Ask 10 different questions
2. Note response times in bottom-right of each answer
3. ✅ **Expected**: All responses <2 seconds

### Load Test (Simple)
1. Ask 20 questions rapidly
2. ✅ **Expected**: All answered without errors
3. Check admin dashboard
4. ✅ **Expected**: All 20 queries logged

## Checklist Summary

- [ ] Admin can login
- [ ] Admin can add Q&A pairs
- [ ] Duplicate detection works
- [ ] Admin can edit/delete Q&A
- [ ] Student can register
- [ ] Student can login
- [ ] Semantic search finds answers
- [ ] Confidence scores shown
- [ ] Feedback system works
- [ ] Unanswered queries logged
- [ ] Dashboard shows correct stats
- [ ] Charts display properly
- [ ] Analytics tab works
- [ ] Search filters Q&A
- [ ] Department filtering works
- [ ] Error messages display
- [ ] Validation works
- [ ] Response time <2s
- [ ] No crashes or freezes

## Bug Reporting

If you find issues, note:
1. What you did (steps)
2. What you expected
3. What actually happened
4. Any error messages
5. Browser console logs (F12)

## Success Criteria

✅ **System is working if:**
- All 18+ test scenarios pass
- No errors in browser console
- No errors in backend terminal
- Response times <2 seconds
- Data persists after restart

---

**Happy Testing! 🎉**

