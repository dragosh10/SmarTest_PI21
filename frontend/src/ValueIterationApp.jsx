import React, { useState } from 'react';

function ValueIterationApp() {
  // Single question mode states
  const [question, setQuestion] = useState(null);
  const [answer, setAnswer] = useState('');
  const [evaluation, setEvaluation] = useState(null);
  
  // Test mode states
  const [mode, setMode] = useState('single'); // 'single', 'test', or 'custom'
  const [numQuestions, setNumQuestions] = useState(3);
  const [testQuestions, setTestQuestions] = useState([]);
  const [testAnswers, setTestAnswers] = useState({});
  const [testEvaluations, setTestEvaluations] = useState({});
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [testCompleted, setTestCompleted] = useState(false);
  
  // Custom mode states
  const [customInput, setCustomInput] = useState('');
  const [customSolution, setCustomSolution] = useState(null);
  
  // Common states
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [difficulty, setDifficulty] = useState('medium');

  const generateQuestion = async () => {
    setLoading(true);
    setError(null);
    setEvaluation(null);
    setAnswer('');
    
    try {
      const response = await fetch('/api/questions/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          type: 'value_iteration',
          difficulty: difficulty
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to generate question');
      }

      const data = await response.json();
      setQuestion(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const generateTest = async () => {
    setLoading(true);
    setError(null);
    setTestQuestions([]);
    setTestAnswers({});
    setTestEvaluations({});
    setCurrentQuestionIndex(0);
    setTestCompleted(false);
    
    try {
      const questions = [];
      for (let i = 0; i < numQuestions; i++) {
        const response = await fetch('/api/questions/generate', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            type: 'value_iteration',
            difficulty: difficulty
          }),
        });

        if (!response.ok) {
          throw new Error(`Failed to generate question ${i + 1}`);
        }

        const data = await response.json();
        questions.push(data);
      }
      
      setTestQuestions(questions);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const submitAnswer = async () => {
    if (!question || !answer.trim()) {
      setError('Please enter an answer');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/evaluate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question_id: question.id,
          answer: answer
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Failed to evaluate answer');
      }

      const data = await response.json();
      setEvaluation(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const submitTestAnswer = async (questionId, answerData) => {
    if (!answerData || !answerData.trim()) {
      setError('Please enter an answer');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/evaluate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question_id: questionId,
          answer: answerData
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Failed to evaluate answer');
      }

      const data = await response.json();
      
      setTestAnswers(prev => ({
        ...prev,
        [questionId]: answerData
      }));
      setTestEvaluations(prev => ({
        ...prev,
        [questionId]: data
      }));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const downloadPDF = async (questionId) => {
    try {
      const response = await fetch(`/api/questions/${questionId}/pdf`);
      
      if (!response.ok) {
        throw new Error('Failed to download PDF');
      }
      
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `question_${questionId.substring(0, 8)}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      setError('Failed to download PDF: ' + err.message);
    }
  };

  const uploadPDFAnswer = async (questionId, pdfFile, isTestMode = false) => {
    if (!pdfFile) {
      setError('Please select a PDF file');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('pdf_file', pdfFile);
      formData.append('question_id', questionId);

      const response = await fetch('/api/evaluate/pdf', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Failed to evaluate PDF');
      }

      const data = await response.json();
      
      if (isTestMode) {
        setTestAnswers(prev => ({
          ...prev,
          [questionId]: data.extracted_answer
        }));
        setTestEvaluations(prev => ({
          ...prev,
          [questionId]: data
        }));
      } else {
        setEvaluation(data);
      }
    } catch (err) {
      setError('Failed to evaluate PDF: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const downloadTestPDF = async () => {
    try {
      const questionIds = testQuestions.map(q => q.id);
      const response = await fetch('/api/test/pdf', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question_ids: questionIds }),
      });
      
      if (!response.ok) {
        throw new Error('Failed to download test PDF');
      }
      
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `value_iteration_test_${testQuestions.length}_questions.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      setError('Failed to download test PDF: ' + err.message);
    }
  };

  const downloadTestWithAnswersPDF = async () => {
    try {
      const questionIds = testQuestions.map(q => q.id);
      const response = await fetch('/api/test/pdf/answers', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question_ids: questionIds }),
      });
      
      if (!response.ok) {
        throw new Error('Failed to download test PDF with answers');
      }
      
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `value_iteration_test_${testQuestions.length}_questions_with_answers.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      setError('Failed to download test PDF with answers: ' + err.message);
    }
  };

  const resetSingleQuestion = () => {
    setQuestion(null);
    setAnswer('');
    setEvaluation(null);
    setError(null);
  };

  const calculateAverageScore = () => {
    if (testQuestions.length === 0) return 0;
    const scores = testQuestions.map(q => {
      const evaluation = testEvaluations[q.id];
      return evaluation?.score || 0;
    });
    const sum = scores.reduce((a, b) => a + b, 0);
    return (sum / scores.length).toFixed(1);
  };

  const solveCustomQuestion = async () => {
    setLoading(true);
    setError(null);
    setCustomSolution(null);

    try {
      const data = JSON.parse(customInput);
      
      if (data.reward === undefined || data.gamma === undefined || !data.neighbors || !data.actions) {
        throw new Error('Input must contain: reward (number), gamma (number), neighbors (array), actions (array)');
      }

      const response = await fetch('/api/questions/solve/valueiteration', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Failed to solve question');
      }

      const solution = await response.json();
      setCustomSolution(solution);
    } catch (err) {
      setError('Failed to solve custom question: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const uploadCustomPDF = async (pdfFile) => {
    if (!pdfFile) {
      setError('Please select a PDF file');
      return;
    }

    setLoading(true);
    setError(null);
    setCustomSolution(null);

    try {
      const formData = new FormData();
      formData.append('pdf_file', pdfFile);

      const extractResponse = await fetch('/api/extract/text', {
        method: 'POST',
        body: formData,
      });

      if (!extractResponse.ok) {
        throw new Error('Failed to extract text from PDF');
      }

      const extractData = await extractResponse.json();
      const extractedText = extractData.text;

      const jsonData = JSON.parse(extractedText);
      
      if (!jsonData.reward || !jsonData.neighbors || !jsonData.actions) {
        throw new Error('PDF must contain JSON with reward, gamma, neighbors, actions');
      }

      setCustomInput(JSON.stringify(jsonData, null, 2));
      
      const response = await fetch('/api/questions/solve/valueiteration', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(jsonData),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Failed to solve question');
      }

      const solution = await response.json();
      setCustomSolution(solution);
    } catch (err) {
      setError('Failed to process PDF: ' + err.message + '. Make sure the PDF contains valid JSON data.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-amber-50 to-orange-100 py-8 px-4">
      <div className="max-w-6xl mx-auto">
        <h1 className="text-4xl font-bold text-center text-gray-800 mb-2">
          Value Iteration
        </h1>
        <p className="text-center text-gray-600 mb-8">
          Învață despre algoritmul Value Iteration pentru MDP (Markov Decision Process)
        </p>

        {/* Mode Selection */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
          <div className="flex gap-4 mb-4">
            <button
              onClick={() => setMode('single')}
              className={`px-6 py-3 rounded-lg font-semibold transition ${
                mode === 'single'
                  ? 'bg-indigo-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              Single Question
            </button>
            <button
              onClick={() => setMode('test')}
              className={`px-6 py-3 rounded-lg font-semibold transition ${
                mode === 'test'
                  ? 'bg-indigo-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              Test Mode
            </button>
            <button
              onClick={() => setMode('custom')}
              className={`px-6 py-3 rounded-lg font-semibold transition ${
                mode === 'custom'
                  ? 'bg-indigo-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              Solve Custom Question
            </button>
          </div>

          {/* Difficulty Selection */}
          <div className="flex items-center gap-4">
            <label className="font-semibold text-gray-700">Difficulty:</label>
            <select
              value={difficulty}
              onChange={(e) => setDifficulty(e.target.value)}
              className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
            >
              <option value="easy">Easy</option>
              <option value="medium">Medium</option>
              <option value="hard">Hard</option>
            </select>
          </div>
        </div>

        {/* Error Display */}
        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
            {error}
          </div>
        )}

        {/* Single Question Mode */}
        {mode === 'single' && (
          <>
            <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-2xl font-semibold text-gray-800">Question</h2>
                <div className="flex gap-3">
                  <button
                    onClick={generateQuestion}
                    disabled={loading}
                    className="bg-indigo-600 hover:bg-indigo-700 text-white font-medium py-2 px-4 rounded-lg transition disabled:opacity-50"
                  >
                    {question ? 'Generate New' : 'Generate Question'}
                  </button>
                  {question && (
                    <>
                      <button
                        onClick={() => downloadPDF(question.id)}
                        className="bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-lg transition"
                      >
                        Download PDF
                      </button>
                      <button
                        onClick={resetSingleQuestion}
                        className="text-gray-600 hover:text-gray-800"
                      >
                        Reset
                      </button>
                    </>
                  )}
                </div>
              </div>

              {loading && !question && (
                <div className="text-center py-8">
                  <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600"></div>
                  <p className="mt-2 text-gray-600">Generating question...</p>
                </div>
              )}

              {question && (
                <>
                  <div className="bg-gray-50 rounded-lg p-4 mb-4">
                    <p className="text-gray-700 whitespace-pre-wrap">{question.text}</p>
                  </div>

                  {!evaluation && (
                    <div className="bg-white rounded-lg shadow-md p-6">
                      <h3 className="text-xl font-semibold text-gray-800 mb-4">
                        Your Answer
                      </h3>
                      <textarea
                        value={answer}
                        onChange={(e) => setAnswer(e.target.value)}
                        placeholder="Enter the U(s) value (you can write in Romanian or English)..."
                        rows="6"
                        className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                      />
                      <div className="mt-4 flex gap-3">
                        <button
                          onClick={submitAnswer}
                          disabled={loading || !answer.trim()}
                          className="bg-green-600 hover:bg-green-700 text-white font-medium py-2 px-6 rounded-lg transition disabled:opacity-50"
                        >
                          {loading ? 'Evaluating...' : 'Submit Answer'}
                        </button>
                        <label className="bg-orange-600 hover:bg-orange-700 text-white font-medium py-2 px-4 rounded-lg transition cursor-pointer">
                          <span>📄 Upload PDF Answer</span>
                          <input
                            type="file"
                            accept="application/pdf"
                            onChange={(e) => {
                              const file = e.target.files[0];
                              if (file) uploadPDFAnswer(question.id, file);
                            }}
                            className="hidden"
                            disabled={loading}
                          />
                        </label>
                      </div>
                    </div>
                  )}

                  {evaluation && (
                    <div className="bg-white rounded-lg shadow-md p-6 mt-6">
                      <h3 className="text-xl font-semibold text-gray-800 mb-4">
                        Evaluation
                      </h3>
                      <div className="mb-4">
                        <div className={`inline-block px-4 py-2 rounded-lg font-bold ${
                          evaluation.score >= 80
                            ? 'bg-green-100 text-green-800'
                            : 'bg-red-100 text-red-800'
                        }`}>
                          Score: {evaluation.score}%
                        </div>
                      </div>
                      <div className="space-y-2">
                        {evaluation.feedback?.map((fb, idx) => (
                          <div key={idx} className="text-gray-700">
                            {fb}
                          </div>
                        ))}
                      </div>
                      {evaluation.correct_answer && (
                        <div className="mt-6 p-4 bg-blue-50 rounded-lg">
                          <h4 className="font-semibold text-gray-800 mb-2">Correct Answer:</h4>
                          <p className="text-gray-700">
                            <strong>U(s):</strong> {evaluation.correct_answer.utility}
                          </p>
                          <p className="text-gray-700 mt-2">
                            <strong>Calculation:</strong> {evaluation.correct_answer.calculation_ro || evaluation.correct_answer.calculation}
                          </p>
                          <p className="text-gray-700 mt-2 whitespace-pre-wrap">
                            <strong>Explanation:</strong> {evaluation.correct_answer.explanation_ro || evaluation.correct_answer.explanation}
                          </p>
                        </div>
                      )}
                    </div>
                  )}
                </>
              )}
            </div>
          </>
        )}

        {/* Test Mode */}
        {mode === 'test' && (
          <>
            {testQuestions.length === 0 ? (
              <div className="bg-white rounded-lg shadow-lg p-6">
                <div className="mb-4">
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Number of Questions:
                  </label>
                  <input
                    type="number"
                    min="1"
                    max="10"
                    value={numQuestions}
                    onChange={(e) => setNumQuestions(parseInt(e.target.value))}
                    className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  />
                </div>
                <button
                  onClick={generateTest}
                  disabled={loading}
                  className="bg-indigo-600 hover:bg-indigo-700 text-white font-medium py-2 px-6 rounded-lg transition disabled:opacity-50"
                >
                  {loading ? 'Generating...' : 'Generate Test'}
                </button>
              </div>
            ) : (
              <div className="bg-white rounded-lg shadow-lg p-6">
                <div className="flex justify-between items-center mb-4">
                  <h2 className="text-2xl font-semibold text-gray-800">
                    Question {currentQuestionIndex + 1} of {testQuestions.length}
                  </h2>
                  <div className="flex gap-3">
                    <button
                      onClick={downloadTestPDF}
                      className="bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-lg transition text-sm"
                    >
                      Download Test PDF
                    </button>
                    <button
                      onClick={downloadTestWithAnswersPDF}
                      className="bg-green-600 hover:bg-green-700 text-white font-medium py-2 px-4 rounded-lg transition text-sm"
                    >
                      Download Test PDF (with Answers)
                    </button>
                  </div>
                </div>

                {/* Progress Bar */}
                <div className="mb-6">
                  <div className="w-full bg-gray-200 rounded-full h-2.5">
                    <div
                      className="bg-gradient-to-r from-amber-600 to-orange-600 h-2.5 rounded-full transition-all"
                      style={{ width: `${((currentQuestionIndex + 1) / testQuestions.length) * 100}%` }}
                    ></div>
                  </div>
                </div>

                {(() => {
                  const currentQuestion = testQuestions[currentQuestionIndex];
                  return (
                    <>
                      <div className="bg-gray-50 rounded-lg p-4 mb-4">
                        <p className="text-gray-700 whitespace-pre-wrap">{currentQuestion.text}</p>
                      </div>

                      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
                        <h3 className="text-xl font-semibold text-gray-800 mb-4">
                          Your Answer
                        </h3>
                        <textarea
                          value={testAnswers[currentQuestion.id] || ''}
                          onChange={(e) => {
                            setTestAnswers(prev => ({
                              ...prev,
                              [currentQuestion.id]: e.target.value
                            }));
                          }}
                          placeholder="Enter the U(s) value..."
                          rows="6"
                          className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                        />
                        <div className="mt-4 flex gap-3">
                          <button
                            onClick={() => submitTestAnswer(currentQuestion.id, testAnswers[currentQuestion.id])}
                            disabled={loading || !testAnswers[currentQuestion.id]?.trim()}
                            className="bg-green-600 hover:bg-green-700 text-white font-medium py-2 px-6 rounded-lg transition disabled:opacity-50"
                          >
                            {loading ? 'Evaluating...' : 'Submit Answer'}
                          </button>
                          <label className="bg-orange-600 hover:bg-orange-700 text-white font-medium py-2 px-4 rounded-lg transition cursor-pointer">
                            <span>📄 Upload PDF Answer</span>
                            <input
                              type="file"
                              accept="application/pdf"
                              onChange={(e) => {
                                const file = e.target.files[0];
                                if (file) uploadPDFAnswer(currentQuestion.id, file, true);
                              }}
                              className="hidden"
                              disabled={loading}
                            />
                          </label>
                        </div>
                      </div>

                      {testEvaluations[currentQuestion.id] && (
                        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
                          <h3 className="text-xl font-semibold text-gray-800 mb-4">
                            Evaluation
                          </h3>
                          <div className="mb-4">
                            <div className={`inline-block px-4 py-2 rounded-lg font-bold ${
                              testEvaluations[currentQuestion.id].score >= 80
                                ? 'bg-green-100 text-green-800'
                                : 'bg-red-100 text-red-800'
                            }`}>
                              Score: {testEvaluations[currentQuestion.id].score}%
                            </div>
                          </div>
                          <div className="space-y-2">
                            {testEvaluations[currentQuestion.id].feedback?.map((fb, idx) => (
                              <div key={idx} className="text-gray-700">
                                {fb}
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      <div className="flex gap-4">
                        <button
                          onClick={() => setCurrentQuestionIndex(prev => Math.max(0, prev - 1))}
                          disabled={currentQuestionIndex === 0}
                          className="bg-gray-600 hover:bg-gray-700 text-white font-medium py-2 px-6 rounded-lg transition disabled:opacity-50"
                        >
                          Previous
                        </button>
                        {currentQuestionIndex < testQuestions.length - 1 ? (
                          <button
                            onClick={() => setCurrentQuestionIndex(prev => prev + 1)}
                            className="bg-indigo-600 hover:bg-indigo-700 text-white font-medium py-2 px-6 rounded-lg transition"
                          >
                            Next
                          </button>
                        ) : (
                          <button
                            onClick={() => setTestCompleted(true)}
                            className="bg-green-600 hover:bg-green-700 text-white font-medium py-2 px-6 rounded-lg transition"
                          >
                            Complete Test
                          </button>
                        )}
                      </div>
                    </>
                  );
                })()}
              </div>
            )}
          </>
        )}

        {/* Custom Question Mode */}
        {mode === 'custom' && (
          <div className="bg-white rounded-lg shadow-lg p-6">
            <h2 className="text-2xl font-semibold text-gray-800 mb-4">
              Solve Custom Value Iteration Question
            </h2>
            
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Input (JSON format):
              </label>
              <textarea
                value={customInput}
                onChange={(e) => setCustomInput(e.target.value)}
                placeholder={`{
  "reward": -0.04,
  "gamma": 0.9,
  "neighbors": [
    {"state": "s_1", "utility": 0.5},
    {"state": "s_2", "utility": -0.3}
  ],
  "actions": [
    {
      "action": "a_1",
      "transitions": [
        {"next_state": "s_1", "probability": 0.6},
        {"next_state": "s_2", "probability": 0.4}
      ]
    },
    {
      "action": "a_2",
      "transitions": [
        {"next_state": "s_1", "probability": 0.3},
        {"next_state": "s_2", "probability": 0.7}
      ]
    }
  ]
}`}
                rows="15"
                className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 font-mono text-sm"
              />
            </div>

            <div className="flex gap-3 mb-4">
              <button
                onClick={solveCustomQuestion}
                disabled={loading || !customInput.trim()}
                className="bg-green-600 hover:bg-green-700 text-white font-medium py-2 px-6 rounded-lg transition disabled:opacity-50"
              >
                {loading ? 'Solving...' : 'Solve'}
              </button>
              <label className="bg-orange-600 hover:bg-orange-700 text-white font-medium py-2 px-4 rounded-lg transition cursor-pointer">
                <span>📄 Upload PDF</span>
                <input
                  type="file"
                  accept="application/pdf"
                  onChange={(e) => {
                    const file = e.target.files[0];
                    if (file) uploadCustomPDF(file);
                  }}
                  className="hidden"
                  disabled={loading}
                />
              </label>
            </div>

            {customSolution && (
              <div className="bg-blue-50 rounded-lg p-6 mt-6">
                <h3 className="text-xl font-semibold text-gray-800 mb-4">
                  Solution
                </h3>
                <div className="space-y-2">
                  <p className="text-gray-700">
                    <strong>U(s):</strong> {customSolution.utility}
                  </p>
                  <p className="text-gray-700">
                    <strong>Optimal Action:</strong> {customSolution.max_action}
                  </p>
                  <p className="text-gray-700">
                    <strong>Max Expected Utility:</strong> {customSolution.max_expected_utility}
                  </p>
                  <p className="text-gray-700">
                    <strong>Calculation:</strong> {customSolution.calculation_ro || customSolution.calculation}
                  </p>
                  <div className="mt-4">
                    <p className="text-gray-700 font-semibold mb-2">Explanation:</p>
                    <p className="text-gray-700 whitespace-pre-wrap">
                      {customSolution.explanation_ro || customSolution.explanation}
                    </p>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default ValueIterationApp;
