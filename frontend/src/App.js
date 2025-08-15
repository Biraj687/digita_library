import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';
import { Button } from './components/ui/button';
import { Input } from './components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './components/ui/tabs';
import { Badge } from './components/ui/badge';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from './components/ui/dialog';
import { Textarea } from './components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/ui/select';
import { BookOpen, MessageSquare, Brain, TrendingUp, Plus, Search, User, LogOut, Library, GraduationCap } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

const faculties = ['Computer Science', 'Information Technology', 'BBA', 'Engineering', 'Mathematics'];

export default function App() {
  const [user, setUser] = useState(null);
  const [activeTab, setActiveTab] = useState('library');
  const [books, setBooks] = useState([]);
  const [notes, setNotes] = useState([]);
  const [messages, setMessages] = useState([]);
  const [users, setUsers] = useState([]);
  const [selectedBook, setSelectedBook] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedFaculty, setSelectedFaculty] = useState('');
  const [loading, setLoading] = useState(false);

  // Auth states
  const [isLogin, setIsLogin] = useState(true);
  const [authData, setAuthData] = useState({
    username: '',
    email: '',
    password: '',
    faculty: ''
  });

  // Form states
  const [newBook, setNewBook] = useState({
    title: '',
    author: '',
    faculty: '',
    subject: '',
    description: '',
    content: ''
  });

  const [newNote, setNewNote] = useState({
    title: '',
    content: '',
    topic: ''
  });

  const [newMessage, setNewMessage] = useState({
    recipient_id: '',
    content: ''
  });

  const [quizRequest, setQuizRequest] = useState({
    topic: '',
    difficulty: 'medium',
    num_questions: 5
  });

  const [generatedQuiz, setGeneratedQuiz] = useState('');

  useEffect(() => {
    const token = localStorage.getItem('token');
    const userData = localStorage.getItem('userData');
    if (token && userData) {
      setUser(JSON.parse(userData));
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      loadBooks();
      loadUsers();
    }
  }, []);

  const loadBooks = async () => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/books`, {
        params: { faculty: selectedFaculty, search: searchQuery }
      });
      setBooks(response.data);
    } catch (error) {
      console.error('Error loading books:', error);
    }
  };

  const loadNotes = async () => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/notes`);
      setNotes(response.data);
    } catch (error) {
      console.error('Error loading notes:', error);
    }
  };

  const loadMessages = async () => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/messages`);
      setMessages(response.data);
    } catch (error) {
      console.error('Error loading messages:', error);
    }
  };

  const loadUsers = async () => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/users`);
      setUsers(response.data);
    } catch (error) {
      console.error('Error loading users:', error);
    }
  };

  const handleAuth = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const endpoint = isLogin ? '/api/auth/login' : '/api/auth/register';
      const data = isLogin 
        ? { email: authData.email, password: authData.password }
        : authData;
      
      const response = await axios.post(`${BACKEND_URL}${endpoint}`, data);
      
      localStorage.setItem('token', response.data.access_token);
      localStorage.setItem('userData', JSON.stringify({
        id: response.data.user_id,
        username: response.data.username
      }));
      
      axios.defaults.headers.common['Authorization'] = `Bearer ${response.data.access_token}`;
      setUser({ id: response.data.user_id, username: response.data.username });
      
      loadBooks();
      loadUsers();
    } catch (error) {
      alert(error.response?.data?.detail || 'Authentication failed');
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('userData');
    delete axios.defaults.headers.common['Authorization'];
    setUser(null);
    setActiveTab('library');
  };

  const handleAddBook = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      await axios.post(`${BACKEND_URL}/api/books`, newBook);
      setNewBook({ title: '', author: '', faculty: '', subject: '', description: '', content: '' });
      loadBooks();
    } catch (error) {
      alert('Error adding book');
    } finally {
      setLoading(false);
    }
  };

  const handleAddNote = async (e) => {
    e.preventDefault();
    if (!selectedBook) return;
    
    setLoading(true);
    try {
      await axios.post(`${BACKEND_URL}/api/notes`, {
        ...newNote,
        book_id: selectedBook.id
      });
      setNewNote({ title: '', content: '', topic: '' });
      loadNotes();
    } catch (error) {
      alert('Error adding note');
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessage = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      await axios.post(`${BACKEND_URL}/api/messages`, newMessage);
      setNewMessage({ recipient_id: '', content: '' });
      loadMessages();
    } catch (error) {
      alert('Error sending message');
    } finally {
      setLoading(false);
    }
  };

  const handleGenerateQuiz = async (e) => {
    e.preventDefault();
    if (!selectedBook) return;
    
    setLoading(true);
    try {
      const response = await axios.post(`${BACKEND_URL}/api/quiz/generate`, {
        ...quizRequest,
        book_id: selectedBook.id
      });
      setGeneratedQuiz(response.data.content);
    } catch (error) {
      alert('Error generating quiz');
    } finally {
      setLoading(false);
    }
  };

  const getProgress = async (userId) => {
    try {
      const response = await axios.get(`${BACKEND_URL}/api/progress/${userId}`);
      alert(`Progress Analysis:\n\nNotes: ${response.data.notes_count}\nQuizzes: ${response.data.quiz_count}\n\nAI Analysis:\n${response.data.ai_analysis}`);
    } catch (error) {
      alert('Error fetching progress');
    }
  };

  useEffect(() => {
    loadBooks();
  }, [selectedFaculty, searchQuery]);

  useEffect(() => {
    if (user && activeTab === 'notes') {
      loadNotes();
    }
    if (user && activeTab === 'messages') {
      loadMessages();
    }
  }, [activeTab, user]);

  if (!user) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-cyan-50 flex items-center justify-center p-4">
        <Card className="w-full max-w-md">
          <CardHeader className="text-center">
            <div className="mx-auto mb-4 p-3 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-full w-16 h-16 flex items-center justify-center">
              <Library className="w-8 h-8 text-white" />
            </div>
            <CardTitle className="text-2xl font-bold text-gray-800">Digital Library</CardTitle>
            <CardDescription>Access thousands of academic resources</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="mb-6">
              <div className="flex rounded-lg bg-gray-100 p-1">
                <button
                  type="button"
                  onClick={() => setIsLogin(true)}
                  className={`flex-1 rounded-md py-2 px-4 text-sm font-medium transition-all ${
                    isLogin ? 'bg-white text-gray-900 shadow-sm' : 'text-gray-500 hover:text-gray-900'
                  }`}
                >
                  Login
                </button>
                <button
                  type="button"
                  onClick={() => setIsLogin(false)}
                  className={`flex-1 rounded-md py-2 px-4 text-sm font-medium transition-all ${
                    !isLogin ? 'bg-white text-gray-900 shadow-sm' : 'text-gray-500 hover:text-gray-900'
                  }`}
                >
                  Register
                </button>
              </div>
            </div>
            
            <form onSubmit={handleAuth} className="space-y-4">
              {!isLogin && (
                <>
                  <Input
                    placeholder="Username"
                    value={authData.username}
                    onChange={(e) => setAuthData({...authData, username: e.target.value})}
                    required
                  />
                  <select
                    className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
                    value={authData.faculty}
                    onChange={(e) => setAuthData({...authData, faculty: e.target.value})}
                    required
                  >
                    <option value="">Select Faculty</option>
                    {faculties.map(faculty => (
                      <option key={faculty} value={faculty}>{faculty}</option>
                    ))}
                  </select>
                </>
              )}
              <Input
                type="email"
                placeholder="Email"
                value={authData.email}
                onChange={(e) => setAuthData({...authData, email: e.target.value})}
                required
              />
              <Input
                type="password"
                placeholder="Password"
                value={authData.password}
                onChange={(e) => setAuthData({...authData, password: e.target.value})}
                required
              />
              <Button type="submit" className="w-full" disabled={loading}>
                {loading ? 'Processing...' : (isLogin ? 'Login' : 'Register')}
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-cyan-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-lg">
                <Library className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">Digital Library</h1>
                <p className="text-sm text-gray-500">Welcome, {user.username}</p>
              </div>
            </div>
            <Button onClick={handleLogout} variant="outline" size="sm">
              <LogOut className="w-4 h-4 mr-2" />
              Logout
            </Button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-5 mb-8">
            <TabsTrigger value="library" className="flex items-center gap-2">
              <BookOpen className="w-4 h-4" />
              Library
            </TabsTrigger>
            <TabsTrigger value="notes" className="flex items-center gap-2">
              <Brain className="w-4 h-4" />
              My Notes
            </TabsTrigger>
            <TabsTrigger value="messages" className="flex items-center gap-2">
              <MessageSquare className="w-4 h-4" />
              Messages
            </TabsTrigger>
            <TabsTrigger value="progress" className="flex items-center gap-2">
              <TrendingUp className="w-4 h-4" />
              Progress
            </TabsTrigger>
            <TabsTrigger value="add-book" className="flex items-center gap-2">
              <Plus className="w-4 h-4" />
              Add Book
            </TabsTrigger>
          </TabsList>

          {/* Library Tab */}
          <TabsContent value="library" className="space-y-6">
            <div className="flex flex-col sm:flex-row gap-4">
              <div className="flex-1">
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                  <Input
                    placeholder="Search books..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="pl-10"
                  />
                </div>
              </div>
              <Select value={selectedFaculty} onValueChange={setSelectedFaculty}>
                <SelectTrigger className="w-full sm:w-48">
                  <SelectValue placeholder="All Faculties" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="">All Faculties</SelectItem>
                  {faculties.map(faculty => (
                    <SelectItem key={faculty} value={faculty}>{faculty}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {books.map((book) => (
                <Card key={book.id} className="hover:shadow-lg transition-shadow">
                  <CardHeader>
                    <div className="flex justify-between items-start">
                      <CardTitle className="text-lg leading-tight">{book.title}</CardTitle>
                      <Badge variant="secondary">{book.faculty}</Badge>
                    </div>
                    <CardDescription>
                      <span className="font-medium">{book.author}</span> • {book.subject}
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm text-gray-600 mb-4 line-clamp-3">{book.description}</p>
                    <div className="flex gap-2">
                      <Dialog>
                        <DialogTrigger asChild>
                          <Button 
                            size="sm" 
                            onClick={() => setSelectedBook(book)}
                            className="flex-1"
                          >
                            Read Book
                          </Button>
                        </DialogTrigger>
                        <DialogContent className="max-w-4xl max-h-[80vh] overflow-y-auto">
                          <DialogHeader>
                            <DialogTitle>{book.title}</DialogTitle>
                            <DialogDescription>by {book.author}</DialogDescription>
                          </DialogHeader>
                          <div className="mt-4">
                            <p className="text-gray-700 leading-relaxed whitespace-pre-wrap">
                              {book.content || book.description}
                            </p>
                          </div>
                        </DialogContent>
                      </Dialog>
                      
                      <Dialog>
                        <DialogTrigger asChild>
                          <Button 
                            size="sm" 
                            variant="outline"
                            onClick={() => setSelectedBook(book)}
                          >
                            <Brain className="w-4 h-4" />
                          </Button>
                        </DialogTrigger>
                        <DialogContent>
                          <DialogHeader>
                            <DialogTitle>AI Study Tools for {book.title}</DialogTitle>
                          </DialogHeader>
                          <Tabs defaultValue="note" className="w-full">
                            <TabsList className="grid w-full grid-cols-2">
                              <TabsTrigger value="note">Add Note</TabsTrigger>
                              <TabsTrigger value="quiz">Generate Quiz</TabsTrigger>
                            </TabsList>
                            <TabsContent value="note">
                              <form onSubmit={handleAddNote} className="space-y-4">
                                <Input
                                  placeholder="Note title"
                                  value={newNote.title}
                                  onChange={(e) => setNewNote({...newNote, title: e.target.value})}
                                  required
                                />
                                <Input
                                  placeholder="Topic (optional)"
                                  value={newNote.topic}
                                  onChange={(e) => setNewNote({...newNote, topic: e.target.value})}
                                />
                                <Textarea
                                  placeholder="Your note content..."
                                  value={newNote.content}
                                  onChange={(e) => setNewNote({...newNote, content: e.target.value})}
                                  rows={4}
                                  required
                                />
                                <Button type="submit" disabled={loading}>
                                  {loading ? 'Creating...' : 'Create AI-Enhanced Note'}
                                </Button>
                              </form>
                            </TabsContent>
                            <TabsContent value="quiz">
                              <form onSubmit={handleGenerateQuiz} className="space-y-4">
                                <Input
                                  placeholder="Quiz topic"
                                  value={quizRequest.topic}
                                  onChange={(e) => setQuizRequest({...quizRequest, topic: e.target.value})}
                                  required
                                />
                                <Select 
                                  value={quizRequest.difficulty} 
                                  onValueChange={(value) => setQuizRequest({...quizRequest, difficulty: value})}
                                >
                                  <SelectTrigger>
                                    <SelectValue />
                                  </SelectTrigger>
                                  <SelectContent>
                                    <SelectItem value="easy">Easy</SelectItem>
                                    <SelectItem value="medium">Medium</SelectItem>
                                    <SelectItem value="hard">Hard</SelectItem>
                                  </SelectContent>
                                </Select>
                                <Input
                                  type="number"
                                  placeholder="Number of questions"
                                  value={quizRequest.num_questions}
                                  onChange={(e) => setQuizRequest({...quizRequest, num_questions: parseInt(e.target.value)})}
                                  min="1"
                                  max="10"
                                />
                                <Button type="submit" disabled={loading}>
                                  {loading ? 'Generating...' : 'Generate Quiz'}
                                </Button>
                                {generatedQuiz && (
                                  <div className="mt-4 p-4 bg-gray-50 rounded-lg">
                                    <h4 className="font-medium mb-2">Generated Quiz:</h4>
                                    <p className="text-sm whitespace-pre-wrap">{generatedQuiz}</p>
                                  </div>
                                )}
                              </form>
                            </TabsContent>
                          </Tabs>
                        </DialogContent>
                      </Dialog>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          {/* Notes Tab */}
          <TabsContent value="notes" className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {notes.map((note) => (
                <Card key={note.id}>
                  <CardHeader>
                    <CardTitle className="text-lg">{note.title}</CardTitle>
                    {note.topic && <Badge variant="outline">{note.topic}</Badge>}
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      <div>
                        <h4 className="font-medium text-sm text-gray-600 mb-1">Your Note:</h4>
                        <p className="text-sm">{note.content}</p>
                      </div>
                      {note.ai_summary && (
                        <div className="bg-blue-50 p-3 rounded-lg">
                          <h4 className="font-medium text-sm text-blue-800 mb-1 flex items-center gap-1">
                            <Brain className="w-3 h-3" />
                            AI Summary:
                          </h4>
                          <p className="text-sm text-blue-700">{note.ai_summary}</p>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          {/* Messages Tab */}
          <TabsContent value="messages" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Send Message</CardTitle>
              </CardHeader>
              <CardContent>
                <form onSubmit={handleSendMessage} className="space-y-4">
                  <Select 
                    value={newMessage.recipient_id} 
                    onValueChange={(value) => setNewMessage({...newMessage, recipient_id: value})}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Select recipient" />
                    </SelectTrigger>
                    <SelectContent>
                      {users.map(u => (
                        <SelectItem key={u.id} value={u.id}>
                          {u.username} ({u.faculty})
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <Textarea
                    placeholder="Your message..."
                    value={newMessage.content}
                    onChange={(e) => setNewMessage({...newMessage, content: e.target.value})}
                    required
                  />
                  <Button type="submit" disabled={loading}>
                    {loading ? 'Sending...' : 'Send Message'}
                  </Button>
                </form>
              </CardContent>
            </Card>

            <div className="space-y-4">
              {messages.map((message) => (
                <Card key={message.id} className={message.sender_id === user.id ? 'ml-12' : 'mr-12'}>
                  <CardContent className="pt-4">
                    <div className="flex justify-between items-start mb-2">
                      <p className="text-sm font-medium">
                        {message.sender_id === user.id ? 'You' : 'Student'}
                      </p>
                      <p className="text-xs text-gray-500">
                        {new Date(message.created_at).toLocaleDateString()}
                      </p>
                    </div>
                    <p className="text-sm">{message.content}</p>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          {/* Progress Tab */}
          <TabsContent value="progress" className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              <Card className="col-span-full">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <TrendingUp className="w-5 h-5" />
                    Your Progress
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <Button onClick={() => getProgress(user.id)}>
                    Get AI Progress Analysis
                  </Button>
                </CardContent>
              </Card>
              
              {users.map((otherUser) => (
                <Card key={otherUser.id}>
                  <CardHeader>
                    <CardTitle className="text-lg flex items-center gap-2">
                      <User className="w-4 h-4" />
                      {otherUser.username}
                    </CardTitle>
                    <CardDescription>{otherUser.faculty}</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <Button 
                      size="sm"
                      onClick={() => getProgress(otherUser.id)}
                    >
                      View Progress
                    </Button>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          {/* Add Book Tab */}
          <TabsContent value="add-book" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Add New Book</CardTitle>
                <CardDescription>Contribute to the digital library</CardDescription>
              </CardHeader>
              <CardContent>
                <form onSubmit={handleAddBook} className="space-y-4">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <Input
                      placeholder="Book title"
                      value={newBook.title}
                      onChange={(e) => setNewBook({...newBook, title: e.target.value})}
                      required
                    />
                    <Input
                      placeholder="Author"
                      value={newBook.author}
                      onChange={(e) => setNewBook({...newBook, author: e.target.value})}
                      required
                    />
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <Select value={newBook.faculty} onValueChange={(value) => setNewBook({...newBook, faculty: value})}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select Faculty" />
                      </SelectTrigger>
                      <SelectContent>
                        {faculties.map(faculty => (
                          <SelectItem key={faculty} value={faculty}>{faculty}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    <Input
                      placeholder="Subject"
                      value={newBook.subject}
                      onChange={(e) => setNewBook({...newBook, subject: e.target.value})}
                      required
                    />
                  </div>
                  <Textarea
                    placeholder="Book description"
                    value={newBook.description}
                    onChange={(e) => setNewBook({...newBook, description: e.target.value})}
                    required
                  />
                  <Textarea
                    placeholder="Book content (optional)"
                    value={newBook.content}
                    onChange={(e) => setNewBook({...newBook, content: e.target.value})}
                    rows={6}
                  />
                  <Button type="submit" disabled={loading}>
                    {loading ? 'Adding...' : 'Add Book'}
                  </Button>
                </form>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}