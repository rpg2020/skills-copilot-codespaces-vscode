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
  const [currentUser, setCurrentUser] = useState(null);
  const [userProgress, setUserProgress] = useState([]);
  const [analytics, setAnalytics] = useState(null);
  const [cases, setCases] = useState([]);
  const [cfeCases, setCfeCases] = useState([]);
  const [questions, setQuestions] = useState([]);
  const [quizQuestions, setQuizQuestions] = useState([]);
  const [studyMaterials, setStudyMaterials] = useState([]);
  const [chatHistory, setChatHistory] = useState([]);
  const [currentMessage, setCurrentMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('dashboard');
  const [selectedCompetency, setSelectedCompetency] = useState('all');
  const [selectedCase, setSelectedCase] = useState(null);
  const [currentQuestion, setCurrentQuestion] = useState(0);
  const [answers, setAnswers] = useState({});
  const [showResults, setShowResults] = useState(false);
  
  // New states for enhanced features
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
    // Create or get demo user
    let storedUser = localStorage.getItem('cfe_user');
    if (storedUser) {
      setCurrentUser(JSON.parse(storedUser));
    } else {
      const demoUser = {
        user_id: 'demo-user-123',
        name: 'Alex Chen',
        email: 'alex.chen@example.com',
        typing_wpm: 38.5
      };
      try {
        await axios.post(`${BACKEND_URL}/api/users`, demoUser);
        setCurrentUser(demoUser);
        localStorage.setItem('cfe_user', JSON.stringify(demoUser));
      } catch (error) {
        console.error('Error creating user:', error);
        setCurrentUser(demoUser); // Use local version if API fails
      }
    }
  };

  const loadData = async () => {
    try {
      const userId = JSON.parse(localStorage.getItem('cfe_user') || '{}').user_id || 'demo-user-123';
      
      const [progressRes, analyticsRes, casesRes, cfeCasesRes, questionsRes, quizQuestionsRes, materialsRes, typingLessonsRes] = await Promise.all([
        axios.get(`${BACKEND_URL}/api/users/${userId}/progress`).catch(() => ({ data: [] })),
        axios.get(`${BACKEND_URL}/api/users/${userId}/analytics`).catch(() => ({ data: null })),
        axios.get(`${BACKEND_URL}/api/cases`).catch(() => ({ data: [] })),
        axios.get(`${BACKEND_URL}/api/cfe-cases`).catch(() => ({ data: [] })),
        axios.get(`${BACKEND_URL}/api/questions`).catch(() => ({ data: [] })),
        axios.get(`${BACKEND_URL}/api/quiz-questions`).catch(() => ({ data: [] })),
        axios.get(`${BACKEND_URL}/api/materials`).catch(() => ({ data: [] })),
        axios.get(`${BACKEND_URL}/api/typing-course`).catch(() => ({ data: [] }))
      ]);

      setUserProgress(progressRes.data);
      setAnalytics(analyticsRes.data);
      setCases(casesRes.data);
      setCfeCases(cfeCasesRes.data);
      setQuestions(questionsRes.data);
      setQuizQuestions(quizQuestionsRes.data);
      setStudyMaterials(materialsRes.data);
      setTypingLessons(typingLessonsRes.data);
    } catch (error) {
      console.error('Error loading data:', error);
    }
  };

  const sendMessageToAI = async () => {
    if (!currentMessage.trim() || isLoading) return;

    setIsLoading(true);
    const userMessage = currentMessage;
    setCurrentMessage('');

    // Add user message to chat
    const newUserMessage = {
      message_type: 'user',
      content: userMessage,
      timestamp: new Date().toISOString()
    };
    setChatHistory(prev => [...prev, newUserMessage]);

    try {
      const response = await axios.post(`${BACKEND_URL}/api/ai-tutor/chat`, {
        user_id: currentUser?.user_id || 'demo-user-123',
        message: userMessage,
        competency_area: selectedCompetency !== 'all' ? selectedCompetency : null,
        context: {
          program_stage: currentUser?.program_stage,
          selected_competency: selectedCompetency
        }
      });

      const aiMessage = {
        message_type: 'ai_tutor',
        content: response.data.response,
        timestamp: response.data.timestamp
      };
      setChatHistory(prev => [...prev, aiMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        message_type: 'ai_tutor',
        content: 'Sorry, I encountered an error. Please try again later.',
        timestamp: new Date().toISOString()
      };
      setChatHistory(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleQuestionAnswer = (questionId, answer) => {
    setAnswers(prev => ({
      ...prev,
      [questionId]: answer
    }));
  };

  const submitQuizAnswers = () => {
    setShowResults(true);
    // Here you would typically send answers to backend for scoring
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

  const renderCFECases = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">Historical CFE Cases (2020-2024)</h2>
        <div className="flex items-center gap-4">
          <select className="px-3 py-2 border rounded-lg bg-white">
            <option value="all">All Years</option>
            <option value="2024">2024</option>
            <option value="2023">2023</option>
            <option value="2022">2022</option>
            <option value="2021">2021</option>
            <option value="2020">2020</option>
          </select>
          <select 
            value={selectedCompetency} 
            onChange={(e) => setSelectedCompetency(e.target.value)}
            className="px-3 py-2 border rounded-lg bg-white"
          >
            <option value="all">All Competencies</option>
            {[...competencyAreas.technical, ...competencyAreas.enabling].map(comp => (
              <option key={comp.id} value={comp.id}>{comp.name}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {cfeCases.map(caseStudy => (
          <Card key={caseStudy.case_id} className="hover:shadow-lg transition-shadow cursor-pointer border-l-4 border-l-red-500">
            <CardHeader>
              <div className="flex items-start justify-between">
                <div>
                  <CardTitle className="text-lg mb-2">{caseStudy.title}</CardTitle>
                  <div className="flex items-center gap-2 mb-3">
                    <Badge variant="destructive" className="bg-red-500">
                      CFE {caseStudy.case_year}
                    </Badge>
                    <Badge variant={caseStudy.difficulty_level === 'advanced' ? 'destructive' : 'secondary'}>
                      {caseStudy.difficulty_level}
                    </Badge>
                    <div className="flex items-center gap-1 text-sm text-gray-600">
                      <Clock className="h-4 w-4" />
                      {caseStudy.time_limit_minutes} min
                    </div>
                  </div>
                  <div className="flex flex-wrap gap-1 mb-3">
                    {caseStudy.competency_areas.map(area => (
                      <Badge key={area} variant="outline" className="text-xs">
                        {area.replace('_', ' ')}
                      </Badge>
                    ))}
                  </div>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-gray-600 mb-4 line-clamp-3">{caseStudy.scenario?.substring(0, 200)}...</p>
              <Button 
                onClick={() => setSelectedCase(caseStudy)} 
                className="w-full"
                variant="outline"
              >
                <Play className="h-4 w-4 mr-2" />
                Practice Historical CFE Case
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );

  const renderCFECases = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">Historical CFE Cases (2020-2024)</h2>
        <div className="flex items-center gap-4">
          <select className="px-3 py-2 border rounded-lg bg-white">
            <option value="all">All Years</option>
            <option value="2024">2024</option>
            <option value="2023">2023</option>
            <option value="2022">2022</option>
            <option value="2021">2021</option>
            <option value="2020">2020</option>
          </select>
          <select 
            value={selectedCompetency} 
            onChange={(e) => setSelectedCompetency(e.target.value)}
            className="px-3 py-2 border rounded-lg bg-white"
          >
            <option value="all">All Competencies</option>
            {[...competencyAreas.technical, ...competencyAreas.enabling].map(comp => (
              <option key={comp.id} value={comp.id}>{comp.name}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {cfeCases.map(caseStudy => (
          <Card key={caseStudy.case_id} className="hover:shadow-lg transition-shadow cursor-pointer border-l-4 border-l-red-500">
            <CardHeader>
              <div className="flex items-start justify-between">
                <div>
                  <CardTitle className="text-lg mb-2">{caseStudy.title}</CardTitle>
                  <div className="flex items-center gap-2 mb-3">
                    <Badge variant="destructive" className="bg-red-500">
                      CFE {caseStudy.case_year}
                    </Badge>
                    <Badge variant={caseStudy.difficulty_level === 'advanced' ? 'destructive' : 'secondary'}>
                      {caseStudy.difficulty_level}
                    </Badge>
                    <div className="flex items-center gap-1 text-sm text-gray-600">
                      <Clock className="h-4 w-4" />
                      {caseStudy.time_limit_minutes} min
                    </div>
                  </div>
                  <div className="flex flex-wrap gap-1 mb-3">
                    {caseStudy.competency_areas.map(area => (
                      <Badge key={area} variant="outline" className="text-xs">
                        {area.replace('_', ' ')}
                      </Badge>
                    ))}
                  </div>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-gray-600 mb-4 line-clamp-3">{caseStudy.scenario?.substring(0, 200)}...</p>
              <Button 
                onClick={() => setSelectedCase(caseStudy)} 
                className="w-full"
                variant="outline"
              >
                <Play className="h-4 w-4 mr-2" />
                Practice Historical CFE Case
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
    <div className="space-y-8">
      {/* Welcome Section */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 p-8 text-white">
        <div className="absolute inset-0 bg-black/20"></div>
        <div className="relative z-10">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-4xl font-bold mb-2">Welcome back, {currentUser?.name}!</h1>
              <p className="text-xl text-purple-200 mb-4">Continue your CPA CFE journey</p>
              <div className="flex items-center gap-4">
                <Badge variant="secondary" className="bg-white/20 text-white">
                  {programStages.find(s => s.id === currentUser?.program_stage)?.name || 'Core 2'}
                </Badge>
                <div className="flex items-center gap-2">
                  <Award className="h-5 w-5 text-yellow-400" />
                  <span>Exam Readiness: {analytics?.exam_readiness?.level || 'Intermediate'}</span>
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

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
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
                <p className="text-sm font-medium text-purple-600">Competencies</p>
                <p className="text-2xl font-bold text-purple-900">{userProgress.length || 8}/11</p>
              </div>
              <Award className="h-8 w-8 text-purple-500" />
            </div>
          </CardContent>
        </Card>
        
        <Card className="bg-gradient-to-br from-amber-50 to-amber-100 border-amber-200">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-amber-600">Readiness</p>
                <p className="text-2xl font-bold text-amber-900">{analytics?.exam_readiness?.level || 'Intermediate'}</p>
              </div>
              <TrendingUp className="h-8 w-8 text-amber-500" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Competency Progress */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Technical Competencies */}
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

        {/* Enabling Competencies */}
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

      {/* Recommendations */}
      {analytics?.exam_readiness?.recommendations && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Lightbulb className="h-5 w-5 text-yellow-600" />
              Personalized Recommendations
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {analytics.exam_readiness.recommendations.map((rec, index) => (
                <div key={index} className="flex items-start gap-3 p-4 rounded-lg bg-yellow-50 border border-yellow-200">
                  <CheckCircle className="h-5 w-5 text-yellow-600 mt-0.5 flex-shrink-0" />
                  <span className="text-sm text-yellow-800">{rec}</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );

  const renderCaseStudies = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">CFE Case Studies</h2>
        <div className="flex items-center gap-4">
          <select 
            value={selectedCompetency} 
            onChange={(e) => setSelectedCompetency(e.target.value)}
            className="px-3 py-2 border rounded-lg bg-white"
          >
            <option value="all">All Competencies</option>
            {[...competencyAreas.technical, ...competencyAreas.enabling].map(comp => (
              <option key={comp.id} value={comp.id}>{comp.name}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {cases.map(caseStudy => (
          <Card key={caseStudy.case_id} className="hover:shadow-lg transition-shadow cursor-pointer">
            <CardHeader>
              <div className="flex items-start justify-between">
                <div>
                  <CardTitle className="text-lg mb-2">{caseStudy.title}</CardTitle>
                  <div className="flex items-center gap-2 mb-3">
                    <Badge variant={caseStudy.difficulty_level === 'advanced' ? 'destructive' : 
                                  caseStudy.difficulty_level === 'intermediate' ? 'secondary' : 'outline'}>
                      {caseStudy.difficulty_level}
                    </Badge>
                    <div className="flex items-center gap-1 text-sm text-gray-600">
                      <Clock className="h-4 w-4" />
                      {caseStudy.time_limit_minutes} min
                    </div>
                  </div>
                  <div className="flex flex-wrap gap-1 mb-3">
                    {caseStudy.competency_areas.map(area => (
                      <Badge key={area} variant="outline" className="text-xs">
                        {area.replace('_', ' ')}
                      </Badge>
                    ))}
                  </div>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-gray-600 mb-4 line-clamp-3">{caseStudy.scenario}</p>
              <Button 
                onClick={() => setSelectedCase(caseStudy)} 
                className="w-full"
                variant="outline"
              >
                <Play className="h-4 w-4 mr-2" />
                Start Case Study
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>

      {selectedCase && (
        <Card className="mt-8">
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              {selectedCase.title}
              <Button variant="outline" onClick={() => setSelectedCase(null)}>Close</Button>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="bg-blue-50 p-6 rounded-lg">
              <h3 className="font-semibold mb-3 text-blue-900">Scenario</h3>
              <p className="text-blue-800">{selectedCase.scenario}</p>
            </div>
            
            <div>
              <h3 className="font-semibold mb-3">Requirements</h3>
              <ul className="space-y-2">
                {selectedCase.requirements.map((req, index) => (
                  <li key={index} className="flex items-start gap-2">
                    <span className="bg-gray-200 text-gray-700 rounded-full w-6 h-6 flex items-center justify-center text-sm font-medium flex-shrink-0 mt-0.5">
                      {index + 1}
                    </span>
                    <span>{req}</span>
                  </li>
                ))}
              </ul>
            </div>
            
            <div className="flex items-center justify-between pt-4 border-t">
              <div className="flex items-center gap-4">
                <div className="flex items-center gap-2">
                  <Clock className="h-4 w-4 text-gray-500" />
                  <span className="text-sm">Time Limit: {selectedCase.time_limit_minutes} minutes</span>
                </div>
              </div>
              <Button size="lg">
                <Play className="h-4 w-4 mr-2" />
                Begin Case
              </Button>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );

  const renderPracticeQuestions = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">Practice Questions</h2>
        <div className="flex items-center gap-4">
          <select 
            value={selectedCompetency} 
            onChange={(e) => setSelectedCompetency(e.target.value)}
            className="px-3 py-2 border rounded-lg bg-white"
          >
            <option value="all">All Competencies</option>
            {competencyAreas.technical.map(comp => (
              <option key={comp.id} value={comp.id}>{comp.name}</option>
            ))}
          </select>
        </div>
      </div>

      {questions.length > 0 && (
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle>Question {currentQuestion + 1} of {questions.length}</CardTitle>
              <Badge variant="outline">
                Level {questions[currentQuestion]?.proficiency_level}
              </Badge>
            </div>
            <Progress value={((currentQuestion + 1) / questions.length) * 100} className="w-full" />
          </CardHeader>
          
          <CardContent className="space-y-6">
            <div className="bg-gray-50 p-6 rounded-lg">
              <p className="text-lg font-medium mb-4">{questions[currentQuestion]?.question_text}</p>
              
              {questions[currentQuestion]?.options && (
                <div className="space-y-3">
                  {questions[currentQuestion].options.map((option, index) => (
                    <button
                      key={index}
                      onClick={() => handleQuestionAnswer(questions[currentQuestion].question_id, option)}
                      className={`w-full text-left p-4 rounded-lg border-2 transition-colors ${
                        answers[questions[currentQuestion].question_id] === option
                          ? 'border-blue-500 bg-blue-50'
                          : 'border-gray-200 hover:border-gray-300'
                      }`}
                    >
                      <span className="font-medium mr-3">{String.fromCharCode(65 + index)}.</span>
                      {option}
                    </button>
                  ))}
                </div>
              )}
            </div>

            <div className="flex items-center justify-between">
              <Button 
                variant="outline" 
                onClick={() => setCurrentQuestion(Math.max(0, currentQuestion - 1))}
                disabled={currentQuestion === 0}
              >
                Previous
              </Button>
              
              {currentQuestion === questions.length - 1 ? (
                <Button onClick={submitQuizAnswers}>
                  Submit Answers
                </Button>
              ) : (
                <Button 
                  onClick={() => setCurrentQuestion(Math.min(questions.length - 1, currentQuestion + 1))}
                  disabled={!answers[questions[currentQuestion]?.question_id]}
                >
                  Next
                </Button>
              )}
            </div>

            {showResults && answers[questions[currentQuestion]?.question_id] && (
              <Alert className={
                answers[questions[currentQuestion].question_id] === questions[currentQuestion].correct_answer
                  ? "border-green-500 bg-green-50"
                  : "border-red-500 bg-red-50"
              }>
                <AlertDescription>
                  <div className="space-y-2">
                    <p className={
                      answers[questions[currentQuestion].question_id] === questions[currentQuestion].correct_answer
                        ? "text-green-800 font-medium"
                        : "text-red-800 font-medium"
                    }>
                      {answers[questions[currentQuestion].question_id] === questions[currentQuestion].correct_answer
                        ? "Correct!" : "Incorrect"}
                    </p>
                    <p className="text-sm"><strong>Explanation:</strong> {questions[currentQuestion].explanation}</p>
                    <p className="text-sm"><strong>Reference:</strong> {questions[currentQuestion].reference_section}</p>
                  </div>
                </AlertDescription>
              </Alert>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );

  const renderAITutor = () => (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 h-[calc(100vh-200px)]">
      {/* Chat Interface */}
      <div className="lg:col-span-2">
        <Card className="h-full flex flex-col">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Brain className="h-5 w-5 text-purple-600" />
              CPA CFE AI Tutor
            </CardTitle>
            <div className="flex items-center gap-2">
              <select 
                value={selectedCompetency} 
                onChange={(e) => setSelectedCompetency(e.target.value)}
                className="px-3 py-1 text-sm border rounded bg-white"
              >
                <option value="all">General Guidance</option>
                {[...competencyAreas.technical, ...competencyAreas.enabling].map(comp => (
                  <option key={comp.id} value={comp.id}>{comp.name}</option>
                ))}
              </select>
            </div>
          </CardHeader>
          
          <CardContent className="flex-1 flex flex-col">
            {/* Chat Messages */}
            <div className="flex-1 overflow-y-auto space-y-4 mb-4 p-4 bg-gray-50 rounded-lg">
              {chatHistory.length === 0 && (
                <div className="text-center text-gray-500 py-8">
                  <Brain className="h-12 w-12 mx-auto mb-4 text-gray-300" />
                  <p>Ask me anything about CPA concepts, case studies, or exam strategy!</p>
                </div>
              )}
              
              {chatHistory.map((message, index) => (
                <div key={index} className={`flex ${message.message_type === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div className={`max-w-[80%] p-3 rounded-lg ${
                    message.message_type === 'user' 
                      ? 'bg-blue-500 text-white' 
                      : 'bg-white border'
                  }`}>
                    {message.message_type === 'ai_tutor' && (
                      <div className="flex items-center gap-2 mb-2">
                        <Avatar className="h-6 w-6">
                          <AvatarFallback className="bg-purple-500 text-white text-xs">AI</AvatarFallback>
                        </Avatar>
                        <span className="text-sm font-medium text-purple-600">CPA Tutor</span>
                      </div>
                    )}
                    <div className="whitespace-pre-wrap">{message.content}</div>
                  </div>
                </div>
              ))}
              
              {isLoading && (
                <div className="flex justify-start">
                  <div className="bg-white border p-3 rounded-lg">
                    <div className="flex items-center gap-2">
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-purple-600"></div>
                      <span className="text-sm">AI Tutor is thinking...</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
            
            {/* Message Input */}
            <div className="flex gap-2">
              <Input
                value={currentMessage}
                onChange={(e) => setCurrentMessage(e.target.value)}
                placeholder="Ask about CPA concepts, cases, or exam strategies..."
                onKeyPress={(e) => e.key === 'Enter' && sendMessageToAI()}
                disabled={isLoading}
              />
              <Button onClick={sendMessageToAI} disabled={isLoading || !currentMessage.trim()}>
                <MessageSquare className="h-4 w-4" />
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
      
      {/* Sidebar */}
      <div className="space-y-6">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm">Quick Topics</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            {[
              "IFRS 15 Revenue Recognition",
              "Ethics Decision Framework", 
              "Audit Risk Assessment",
              "Management Accounting KPIs",
              "CFE Time Management Tips",
              "Case Writing Structure"
            ].map(topic => (
              <Button
                key={topic}
                variant="ghost"
                size="sm"
                className="w-full justify-start text-left h-auto p-2"
                onClick={() => setCurrentMessage(`Can you explain ${topic}?`)}
              >
                <ChevronRight className="h-3 w-3 mr-2 flex-shrink-0" />
                <span className="text-xs">{topic}</span>
              </Button>
            ))}
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader>
            <CardTitle className="text-sm">Study Tips</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <div className="text-xs space-y-2">
              <div className="flex items-start gap-2">
                <Zap className="h-3 w-3 text-yellow-500 mt-0.5 flex-shrink-0" />
                <span>Practice cases daily for 2-3 hours</span>
              </div>
              <div className="flex items-start gap-2">
                <Clock className="h-3 w-3 text-blue-500 mt-0.5 flex-shrink-0" />
                <span>Time yourself on every practice</span>
              </div>
              <div className="flex items-start gap-2">
                <BookOpen className="h-3 w-3 text-green-500 mt-0.5 flex-shrink-0" />
                <span>Review feedback thoroughly</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );

  const renderStudyMaterials = () => (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">Study Materials</h2>
        <div className="flex items-center gap-4">
          <select 
            value={selectedCompetency} 
            onChange={(e) => setSelectedCompetency(e.target.value)}
            className="px-3 py-2 border rounded-lg bg-white"
          >
            <option value="all">All Materials</option>
            {[...competencyAreas.technical, ...competencyAreas.enabling].map(comp => (
              <option key={comp.id} value={comp.id}>{comp.name}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {studyMaterials
          .filter(material => selectedCompetency === 'all' || material.competency_area === selectedCompetency)
          .map(material => (
          <Card key={material.material_id} className="hover:shadow-lg transition-shadow">
            <CardHeader>
              <div className="flex items-start justify-between">
                <div>
                  <Badge variant="outline" className="mb-2">
                    {material.material_type}
                  </Badge>
                  <CardTitle className="text-lg">{material.title}</CardTitle>
                </div>
                <div className={`p-2 rounded-lg ${getCompetencyColor(material.competency_area)} text-white`}>
                  <BookOpen className="h-4 w-4" />
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="text-sm text-gray-600 max-h-32 overflow-hidden">
                  <pre className="whitespace-pre-wrap font-sans">{material.content.substring(0, 200)}...</pre>
                </div>
                <div className="flex flex-wrap gap-1">
                  {material.tags.map(tag => (
                    <Badge key={tag} variant="secondary" className="text-xs">
                      {tag}
                    </Badge>
                  ))}
                </div>
                <Button variant="outline" className="w-full">
                  <BookOpen className="h-4 w-4 mr-2" />
                  View Material
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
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
                <p className="text-sm text-gray-600">Your path to CFE success</p>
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
          <TabsList className="grid w-full grid-cols-7 mb-8">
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
              Typing
            </TabsTrigger>
            <TabsTrigger value="quiz" className="flex items-center gap-2">
              <Brain className="h-4 w-4" />
              Quizzes
            </TabsTrigger>
            <TabsTrigger value="questions" className="flex items-center gap-2">
              <Target className="h-4 w-4" />
              Practice
            </TabsTrigger>
            <TabsTrigger value="ai-tutor" className="flex items-center gap-2">
              <Brain className="h-4 w-4" />
              AI Tutor
            </TabsTrigger>
            <TabsTrigger value="materials" className="flex items-center gap-2">
              <BookOpen className="h-4 w-4" />
              Materials
            </TabsTrigger>
          </TabsList>

          <TabsContent value="dashboard">{renderDashboard()}</TabsContent>
          <TabsContent value="cfe-cases">{renderCFECases()}</TabsContent>
          <TabsContent value="typing">{renderTypingCourse()}</TabsContent>
          <TabsContent value="quiz">{renderQuizSection()}</TabsContent>
          <TabsContent value="questions">{renderPracticeQuestions()}</TabsContent>
          <TabsContent value="ai-tutor">{renderAITutor()}</TabsContent>
          <TabsContent value="materials">{renderStudyMaterials()}</TabsContent>
        </Tabs>
      </main>
    </div>
  );
}

export default App;