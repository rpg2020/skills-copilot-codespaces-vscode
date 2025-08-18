import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Calendar, BookOpen, Target, MessageSquare, Award, BarChart3, Users, CheckCircle, Clock, Brain, Star, TrendingUp, ChevronRight, Play, User, Settings, Search, Filter, Zap, Shield, Lightbulb, PieChart, Keyboard, FileText, Timer, Activity } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from './components/ui/card';
import { Button } from './components/ui/button';
import { Progress } from './components/ui/progress';
import { Badge } from './components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './components/ui/tabs';
import { Input } from './components/ui/input';
import { Textarea } from './components/ui/textarea';
import { Avatar, AvatarFallback } from './components/ui/avatar';
import { Alert, AlertDescription } from './components/ui/alert';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

function App() {
  // Core states
  const [currentUser, setCurrentUser] = useState(null);
  const [userProgress, setUserProgress] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [cases, setCases] = useState([]);
  const [cfeCases, setCfeCases] = useState([]);
  const [questions, setQuestions] = useState([]);
  const [studyMaterials, setStudyMaterials] = useState([]);
  const [chatHistory, setChatHistory] = useState([]);
  const [currentMessage, setCurrentMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('dashboard');
  const [selectedCompetency, setSelectedCompetency] = useState('all');
  const [selectedCase, setSelectedCase] = useState(null);

  // Enhanced features states
  const [typingLessons, setTypingLessons] = useState([]);
  const [currentTypingSession, setCurrentTypingSession] = useState(null);
  const [typingText, setTypingText] = useState('');
  const [typingStartTime, setTypingStartTime] = useState(null);
  const [typingStats, setTypingStats] = useState({ wpm: 0, accuracy: 0, errors: 0 });
  const [quizSession, setQuizSession] = useState(null);
  const [currentQuizQuestion, setCurrentQuizQuestion] = useState(0);
  const [quizAnswers, setQuizAnswers] = useState({});
  const [showQuizResults, setShowQuizResults] = useState(false);

  // Competency areas mapping
  const competencyAreas = {
    technical: [
      { id: 'financial_reporting', name: 'Financial Reporting', icon: BookOpen, color: 'bg-blue-500' },
      { id: 'strategy_governance', name: 'Strategy & Governance', icon: Target, color: 'bg-purple-500' },
      { id: 'management_accounting', name: 'Management Accounting', icon: BarChart3, color: 'bg-green-500' },
      { id: 'audit_assurance', name: 'Audit & Assurance', icon: Shield, color: 'bg-red-500' },
      { id: 'finance', name: 'Finance', icon: TrendingUp, color: 'bg-yellow-500' },
      { id: 'taxation', name: 'Taxation', icon: PieChart, color: 'bg-indigo-500' }
    ],
    enabling: [
      { id: 'ethics', name: 'Ethics', icon: Star, color: 'bg-pink-500' },
      { id: 'leadership', name: 'Leadership', icon: Users, color: 'bg-orange-500' },
      { id: 'communication', name: 'Communication', icon: MessageSquare, color: 'bg-teal-500' },
      { id: 'collaboration', name: 'Collaboration', icon: Users, color: 'bg-cyan-500' },
      { id: 'problem_solving', name: 'Problem Solving', icon: Lightbulb, color: 'bg-amber-500' }
    ]
  };

  const programStages = [
    { id: 'entry_level', name: 'Entry Level', progress: 10 },
    { id: 'core1', name: 'Core 1', progress: 25 },
    { id: 'core2', name: 'Core 2', progress: 40 },
    { id: 'electives', name: 'Electives', progress: 60 },
    { id: 'capstone1', name: 'Capstone 1', progress: 80 },
    { id: 'capstone2', name: 'Capstone 2', progress: 95 }
  ];

  useEffect(() => {
    initializeUser();
    loadData();
  }, []);

  const initializeUser = async () => {
    let storedUser = localStorage.getItem('cfe_user');
    if (storedUser) {
      setCurrentUser(JSON.parse(storedUser));
    } else {
      const demoUser = {
        user_id: 'demo-user-123',
        name: 'Alex Chen',
        email: 'alex.chen@example.com',
        program_stage: 'core2',
        typing_wpm: 38.5
      };
      try {
        await axios.post(`${BACKEND_URL}/api/users`, demoUser);
        setCurrentUser(demoUser);
        localStorage.setItem('cfe_user', JSON.stringify(demoUser));
      } catch (error) {
        console.error('Error creating user:', error);
        setCurrentUser(demoUser);
      }
    }
  };

  const loadData = async () => {
    try {
      const userId = JSON.parse(localStorage.getItem('cfe_user') || '{}').user_id || 'demo-user-123';
      
      const [progressRes, analyticsRes, casesRes, cfeCasesRes, questionsRes, materialsRes, typingLessonsRes] = await Promise.all([
        axios.get(`${BACKEND_URL}/api/users/${userId}/progress`).catch(() => ({ data: [] })),
        axios.get(`${BACKEND_URL}/api/users/${userId}/analytics`).catch(() => ({ data: null })),
        axios.get(`${BACKEND_URL}/api/cases`).catch(() => ({ data: [] })),
        axios.get(`${BACKEND_URL}/api/cfe-cases`).catch(() => ({ data: [] })),
        axios.get(`${BACKEND_URL}/api/questions`).catch(() => ({ data: [] })),
        axios.get(`${BACKEND_URL}/api/materials`).catch(() => ({ data: [] })),
        axios.get(`${BACKEND_URL}/api/typing-course`).catch(() => ({ data: [] }))
      ]);

      setUserProgress(progressRes.data);
      setAnalytics(analyticsRes.data);
      setCases(casesRes.data);
      setCfeCases(cfeCasesRes.data);
      setQuestions(questionsRes.data);
      setStudyMaterials(materialsRes.data);
      setTypingLessons(typingLessonsRes.data);
    } catch (error) {
      console.error('Error loading data:', error);
    }
  };

  const getCompetencyProgress = (competencyId) => {
    const progress = userProgress.find(p => p.competency_area === competencyId);
    return progress ? progress.progress_percentage : 0;
  };

  const getCompetencyColor = (competencyId) => {
    const allCompetencies = [...competencyAreas.technical, ...competencyAreas.enabling];
    const competency = allCompetencies.find(c => c.id === competencyId);
    return competency ? competency.color : 'bg-gray-500';
  };

  // Quiz Functions
  const startQuizSession = async (competencyArea) => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/quiz-questions`, {
        params: { competency_area: competencyArea, limit: 10 }
      });
      
      const session = {
        session_id: `quiz_${Date.now()}`,
        user_id: currentUser?.user_id,
        competency_area: competencyArea,
        questions: response.data
      };
      
      setQuizSession(session);
      setCurrentQuizQuestion(0);
      setQuizAnswers({});
      setShowQuizResults(false);
    } catch (error) {
      console.error('Error starting quiz:', error);
    }
  };

  const handleQuizAnswer = (questionId, answer) => {
    setQuizAnswers(prev => ({
      ...prev,
      [questionId]: answer
    }));
  };

  const submitQuiz = async () => {
    if (!quizSession) return;
    
    let correct = 0;
    quizSession.questions.forEach(q => {
      if (quizAnswers[q.question_id] === q.correct_answer) {
        correct++;
      }
    });
    
    const scorePercentage = (correct / quizSession.questions.length) * 100;
    
    try {
      await axios.post(`${BACKEND_URL}/api/quiz-sessions`, {
        session_id: quizSession.session_id,
        user_id: quizSession.user_id,
        competency_area: quizSession.competency_area,
        questions_attempted: quizSession.questions.length,
        questions_correct: correct,
        score_percentage: scorePercentage,
        completed: true
      });
      
      setShowQuizResults(true);
    } catch (error) {
      console.error('Error submitting quiz:', error);
    }
  };

  // Typing Course Functions
  const startTypingSession = (lesson) => {
    const session = {
      session_id: `typing_${Date.now()}`,
      user_id: currentUser?.user_id,
      session_type: lesson.session_type,
      text_content: lesson.exercises[0],
      lesson_data: lesson
    };
    setCurrentTypingSession(session);
    setTypingText('');
    setTypingStartTime(null);
    setTypingStats({ wpm: 0, accuracy: 0, errors: 0 });
  };

  const handleTypingInput = (inputText) => {
    if (!typingStartTime) {
      setTypingStartTime(new Date());
    }
    
    setTypingText(inputText);
    
    if (currentTypingSession) {
      const targetText = currentTypingSession.text_content;
      const timeElapsed = typingStartTime ? (new Date() - typingStartTime) / 1000 / 60 : 0;
      const wordsTyped = inputText.trim().split(' ').length;
      const wpm = timeElapsed > 0 ? (wordsTyped / timeElapsed) : 0;
      
      let correctChars = 0;
      let errors = 0;
      for (let i = 0; i < Math.min(inputText.length, targetText.length); i++) {
        if (inputText[i] === targetText[i]) {
          correctChars++;
        } else {
          errors++;
        }
      }
      const accuracy = inputText.length > 0 ? (correctChars / inputText.length) * 100 : 100;
      
      setTypingStats({
        wpm: Math.round(wpm),
        accuracy: Math.round(accuracy),
        errors: errors
      });
      
      if (inputText === targetText) {
        completeTypingSession(wpm, accuracy, errors);
      }
    }
  };

  const completeTypingSession = async (finalWpm, finalAccuracy, totalErrors) => {
    if (!currentTypingSession) return;
    
    try {
      await axios.post(`${BACKEND_URL}/api/typing-sessions`, {
        ...currentTypingSession,
        wpm: finalWpm,
        accuracy: finalAccuracy,
        errors: totalErrors,
        duration_seconds: typingStartTime ? (new Date() - typingStartTime) / 1000 : 0,
        completed: true
      });
      
      if (finalWpm > (currentUser?.typing_wpm || 0)) {
        const updatedUser = { ...currentUser, typing_wpm: finalWpm };
        setCurrentUser(updatedUser);
        localStorage.setItem('cfe_user', JSON.stringify(updatedUser));
      }
      
      alert(`Session completed! WPM: ${finalWpm}, Accuracy: ${finalAccuracy}%`);
      setCurrentTypingSession(null);
      
    } catch (error) {
      console.error('Error saving typing session:', error);
    }
  };

  const renderEnhancedDashboard = () => (
    <div className="space-y-8">
      {/* Welcome Section */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 p-8 text-white">
        <div className="absolute inset-0 bg-black/20"></div>
        <div className="relative z-10">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-4xl font-bold mb-2">Welcome back, {currentUser?.name}!</h1>
              <p className="text-xl text-purple-200 mb-4">Master your CPA CFE journey with enhanced tools</p>
              <div className="flex items-center gap-4">
                <Badge variant="secondary" className="bg-white/20 text-white">
                  {programStages.find(s => s.id === currentUser?.program_stage)?.name || 'Core 2'}
                </Badge>
                <div className="flex items-center gap-2">
                  <Award className="h-5 w-5 text-yellow-400" />
                  <span>Readiness: {analytics?.exam_readiness?.level || 'Intermediate'}</span>
                </div>
                <div className="flex items-center gap-2">
                  <Keyboard className="h-5 w-5 text-blue-300" />
                  <span>Speed: {Math.round(currentUser?.typing_wpm || 0)} WPM</span>
                </div>
              </div>
            </div>
            <div className="text-right">
              <div className="text-3xl font-bold mb-1">{analytics?.exam_readiness?.percentage || 65}%</div>
              <div className="text-sm text-purple-200">Overall Progress</div>
            </div>
          </div>
        </div>
      </div>

      {/* Enhanced Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-5 gap-6">
        <Card className="bg-gradient-to-br from-blue-50 to-blue-100 border-blue-200">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-blue-600">Study Sessions</p>
                <p className="text-2xl font-bold text-blue-900">{analytics?.total_sessions || 24}</p>
              </div>
              <BookOpen className="h-8 w-8 text-blue-500" />
            </div>
          </CardContent>
        </Card>
        
        <Card className="bg-gradient-to-br from-green-50 to-green-100 border-green-200">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-green-600">Average Score</p>
                <p className="text-2xl font-bold text-green-900">{analytics?.average_score || 78}%</p>
              </div>
              <Target className="h-8 w-8 text-green-500" />
            </div>
          </CardContent>
        </Card>
        
        <Card className="bg-gradient-to-br from-purple-50 to-purple-100 border-purple-200">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-purple-600">CFE Cases</p>
                <p className="text-2xl font-bold text-purple-900">{cfeCases.length || 100}</p>
              </div>
              <FileText className="h-8 w-8 text-purple-500" />
            </div>
          </CardContent>
        </Card>
        
        <Card className="bg-gradient-to-br from-orange-50 to-orange-100 border-orange-200">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-orange-600">Typing Speed</p>
                <p className="text-2xl font-bold text-orange-900">{Math.round(currentUser?.typing_wpm || 0)}</p>
                <p className="text-xs text-orange-600">WPM</p>
              </div>
              <Keyboard className="h-8 w-8 text-orange-500" />
            </div>
          </CardContent>
        </Card>
        
        <Card className="bg-gradient-to-br from-amber-50 to-amber-100 border-amber-200">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-amber-600">Readiness</p>
                <p className="text-xl font-bold text-amber-900">{analytics?.exam_readiness?.level || 'Intermediate'}</p>
              </div>
              <TrendingUp className="h-8 w-8 text-amber-500" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Competency Progress */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Brain className="h-5 w-5 text-blue-600" />
              Technical Competencies
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {competencyAreas.technical.map(competency => {
              const Icon = competency.icon;
              const progress = getCompetencyProgress(competency.id);
              return (
                <div key={competency.id} className="flex items-center justify-between p-3 rounded-lg bg-gray-50 hover:bg-gray-100 transition-colors">
                  <div className="flex items-center gap-3">
                    <div className={`p-2 rounded-lg ${competency.color} text-white`}>
                      <Icon className="h-4 w-4" />
                    </div>
                    <span className="font-medium">{competency.name}</span>
                  </div>
                  <div className="flex items-center gap-3">
                    <Progress value={progress} className="w-20" />
                    <span className="text-sm font-medium text-gray-600 w-12">{progress}%</span>
                  </div>
                </div>
              );
            })}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Users className="h-5 w-5 text-purple-600" />
              Enabling Competencies
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {competencyAreas.enabling.map(competency => {
              const Icon = competency.icon;
              const progress = getCompetencyProgress(competency.id);
              return (
                <div key={competency.id} className="flex items-center justify-between p-3 rounded-lg bg-gray-50 hover:bg-gray-100 transition-colors">
                  <div className="flex items-center gap-3">
                    <div className={`p-2 rounded-lg ${competency.color} text-white`}>
                      <Icon className="h-4 w-4" />
                    </div>
                    <span className="font-medium">{competency.name}</span>
                  </div>
                  <div className="flex items-center gap-3">
                    <Progress value={progress} className="w-20" />
                    <span className="text-sm font-medium text-gray-600 w-12">{progress}%</span>
                  </div>
                </div>
              );
            })}
          </CardContent>
        </Card>
      </div>
    </div>
  );

  const renderCFECases = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">Historical CFE Cases (2020-2024)</h2>
        <Badge className="bg-red-100 text-red-800">
          {cfeCases.length} Historical Cases Available
        </Badge>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
        {cfeCases.slice(0, 12).map(caseStudy => (
          <Card key={caseStudy.case_id} className="hover:shadow-lg transition-shadow cursor-pointer border-l-4 border-l-red-500">
            <CardHeader>
              <CardTitle className="text-lg mb-2">{caseStudy.title}</CardTitle>
              <div className="flex items-center gap-2 mb-3">
                <Badge variant="destructive" className="bg-red-500">
                  CFE {caseStudy.case_year}
                </Badge>
                <Badge variant="secondary">
                  {caseStudy.difficulty_level}
                </Badge>
                <div className="flex items-center gap-1 text-sm text-gray-600">
                  <Clock className="h-4 w-4" />
                  {caseStudy.time_limit_minutes}m
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="flex flex-wrap gap-1 mb-3">
                {caseStudy.competency_areas?.slice(0, 3).map(area => (
                  <Badge key={area} variant="outline" className="text-xs">
                    {area.replace('_', ' ')}
                  </Badge>
                ))}
              </div>
              <Button 
                onClick={() => setSelectedCase(caseStudy)} 
                className="w-full"
                variant="outline"
              >
                <Play className="h-4 w-4 mr-2" />
                Practice CFE Case
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );

  const renderTypingCourse = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">CFE Typing Course</h2>
        <div className="flex items-center gap-4">
          <Badge variant="outline" className="text-sm">
            Current: {Math.round(currentUser?.typing_wpm || 0)} WPM
          </Badge>
          <Badge variant={currentUser?.typing_wpm >= 45 ? "default" : "secondary"}>
            Target: 45+ WPM
          </Badge>
        </div>
      </div>

      {!currentTypingSession ? (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {typingLessons.map(lesson => (
            <Card key={lesson.lesson_id} className="hover:shadow-lg transition-shadow">
              <CardHeader>
                <CardTitle className="text-lg flex items-center gap-2">
                  <Keyboard className="h-5 w-5 text-blue-600" />
                  {lesson.title}
                </CardTitle>
                <Badge variant={lesson.difficulty === 'beginner' ? 'outline' : 
                              lesson.difficulty === 'intermediate' ? 'secondary' : 'destructive'}>
                  {lesson.difficulty}
                </Badge>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-gray-600 mb-4">{lesson.description}</p>
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-2">
                    <Timer className="h-4 w-4 text-gray-500" />
                    <span className="text-sm">Target: {lesson.target_wpm} WPM</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <Activity className="h-4 w-4 text-gray-500" />
                    <span className="text-sm">{lesson.exercises?.length || 3} exercises</span>
                  </div>
                </div>
                <Button 
                  onClick={() => startTypingSession(lesson)}
                  className="w-full"
                >
                  <Play className="h-4 w-4 mr-2" />
                  Start Lesson
                </Button>
              </CardContent>
            </Card>
          ))}
        </div>
      ) : (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span className="flex items-center gap-2">
                <Keyboard className="h-5 w-5" />
                {currentTypingSession.lesson_data?.title}
              </span>
              <Button variant="outline" onClick={() => setCurrentTypingSession(null)}>
                End Session
              </Button>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="grid grid-cols-3 gap-4">
              <Card className="bg-blue-50">
                <CardContent className="p-4 text-center">
                  <div className="text-2xl font-bold text-blue-600">{typingStats.wpm}</div>
                  <div className="text-sm text-blue-600">WPM</div>
                </CardContent>
              </Card>
              <Card className="bg-green-50">
                <CardContent className="p-4 text-center">
                  <div className="text-2xl font-bold text-green-600">{typingStats.accuracy}%</div>
                  <div className="text-sm text-green-600">Accuracy</div>
                </CardContent>
              </Card>
              <Card className="bg-red-50">
                <CardContent className="p-4 text-center">
                  <div className="text-2xl font-bold text-red-600">{typingStats.errors}</div>
                  <div className="text-sm text-red-600">Errors</div>
                </CardContent>
              </Card>
            </div>

            <div className="space-y-4">
              <div className="p-4 bg-gray-100 rounded-lg font-mono text-sm">
                {currentTypingSession.text_content}
              </div>
              
              <Textarea
                value={typingText}
                onChange={(e) => handleTypingInput(e.target.value)}
                placeholder="Start typing the text above..."
                className="font-mono"
                rows={4}
              />
              
              <div className="flex items-center justify-between text-sm text-gray-600">
                <span>Progress: {typingText.length}/{currentTypingSession.text_content.length} characters</span>
                <span>Target: {currentTypingSession.lesson_data?.target_wpm} WPM</span>
              </div>
              
              <Progress 
                value={(typingText.length / currentTypingSession.text_content.length) * 100} 
                className="w-full"
              />
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );

  const renderQuizSection = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">Knowledge Retention Quizzes</h2>
        <Badge className="bg-purple-100 text-purple-800">
          Spaced Repetition Learning
        </Badge>
      </div>

      {!quizSession ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {competencyAreas.technical.map(competency => {
            const Icon = competency.icon;
            return (
              <Card key={competency.id} className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <div className={`p-2 rounded-lg ${competency.color} text-white`}>
                      <Icon className="h-4 w-4" />
                    </div>
                    {competency.name}
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-gray-600 mb-4">
                    Test retention with adaptive spaced repetition
                  </p>
                  <Button 
                    onClick={() => startQuizSession(competency.id)}
                    className="w-full"
                  >
                    <Brain className="h-4 w-4 mr-2" />
                    Start 10-Question Quiz
                  </Button>
                </CardContent>
              </Card>
            );
          })}
        </div>
      ) : (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span>
                Question {currentQuizQuestion + 1} of {quizSession.questions?.length || 0}
              </span>
              <Button variant="outline" onClick={() => setQuizSession(null)}>
                End Quiz
              </Button>
            </CardTitle>
            <Progress 
              value={((currentQuizQuestion + 1) / (quizSession.questions?.length || 1)) * 100} 
              className="w-full" 
            />
          </CardHeader>
          
          <CardContent className="space-y-6">
            {quizSession.questions?.[currentQuizQuestion] && (
              <>
                <div className="bg-gray-50 p-6 rounded-lg">
                  <p className="text-lg font-medium mb-4">
                    {quizSession.questions[currentQuizQuestion].question_text}
                  </p>
                  
                  <div className="space-y-3">
                    {quizSession.questions[currentQuizQuestion].options?.map((option, index) => (
                      <button
                        key={index}
                        onClick={() => handleQuizAnswer(quizSession.questions[currentQuizQuestion].question_id, option)}
                        className={`w-full text-left p-4 rounded-lg border-2 transition-colors ${
                          quizAnswers[quizSession.questions[currentQuizQuestion].question_id] === option
                            ? 'border-blue-500 bg-blue-50'
                            : 'border-gray-200 hover:border-gray-300'
                        }`}
                      >
                        <span className="font-medium mr-3">{String.fromCharCode(65 + index)}.</span>
                        {option}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="flex items-center justify-between">
                  <Button 
                    variant="outline" 
                    onClick={() => setCurrentQuizQuestion(Math.max(0, currentQuizQuestion - 1))}
                    disabled={currentQuizQuestion === 0}
                  >
                    Previous
                  </Button>
                  
                  {currentQuizQuestion === (quizSession.questions?.length || 1) - 1 ? (
                    <Button onClick={submitQuiz}>
                      Submit Quiz
                    </Button>
                  ) : (
                    <Button 
                      onClick={() => setCurrentQuizQuestion(Math.min((quizSession.questions?.length || 1) - 1, currentQuizQuestion + 1))}
                      disabled={!quizAnswers[quizSession.questions?.[currentQuizQuestion]?.question_id]}
                    >
                      Next
                    </Button>
                  )}
                </div>

                {showQuizResults && (
                  <Alert className="border-green-500 bg-green-50">
                    <AlertDescription>
                      <p className="text-green-800 font-medium">
                        Quiz completed! Check your results above.
                      </p>
                    </AlertDescription>
                  </Alert>
                )}
              </>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="bg-gradient-to-br from-blue-600 to-purple-600 p-2 rounded-lg">
                <Award className="h-6 w-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">CPA CFE Mastery</h1>
                <p className="text-sm text-gray-600">Enhanced with 100+ CFE cases, typing & retention tools</p>
              </div>
            </div>
            
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2">
                <Avatar>
                  <AvatarFallback>{currentUser?.name?.charAt(0) || 'A'}</AvatarFallback>
                </Avatar>
                <div className="text-right">
                  <p className="text-sm font-medium">{currentUser?.name}</p>
                  <p className="text-xs text-gray-600">{currentUser?.program_stage?.replace('_', ' ')}</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-5 mb-8">
            <TabsTrigger value="dashboard" className="flex items-center gap-2">
              <BarChart3 className="h-4 w-4" />
              Dashboard
            </TabsTrigger>
            <TabsTrigger value="cfe-cases" className="flex items-center gap-2">
              <FileText className="h-4 w-4" />
              CFE Cases
            </TabsTrigger>
            <TabsTrigger value="typing" className="flex items-center gap-2">
              <Keyboard className="h-4 w-4" />
              Typing Course
            </TabsTrigger>
            <TabsTrigger value="quiz" className="flex items-center gap-2">
              <Brain className="h-4 w-4" />
              Retention Quizzes
            </TabsTrigger>
            <TabsTrigger value="ai-tutor" className="flex items-center gap-2">
              <MessageSquare className="h-4 w-4" />
              AI Tutor
            </TabsTrigger>
          </TabsList>

          <TabsContent value="dashboard">{renderEnhancedDashboard()}</TabsContent>
          <TabsContent value="cfe-cases">{renderCFECases()}</TabsContent>
          <TabsContent value="typing">{renderTypingCourse()}</TabsContent>
          <TabsContent value="quiz">{renderQuizSection()}</TabsContent>
          <TabsContent value="ai-tutor">
            <div className="text-center py-12">
              <Brain className="h-16 w-16 mx-auto mb-4 text-gray-400" />
              <h3 className="text-xl font-semibold text-gray-700 mb-2">AI Tutor Coming Soon</h3>
              <p className="text-gray-500">Enhanced AI tutoring with typing and retention support</p>
            </div>
          </TabsContent>
        </Tabs>
      </main>
    </div>
  );
}

export default App;