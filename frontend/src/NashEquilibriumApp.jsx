import React, { useState } from 'react';

function NashEquilibriumApp() {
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
          type: 'nash_equilibrium',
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
            type: 'nash_equilibrium',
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
        throw new Error('Failed to evaluate answer');
      }

      const data = await response.json();
      setEvaluation(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const submitTestAnswer = async (questionId, answerText) => {
    if (!answerText.trim()) {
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
          answer: answerText
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to evaluate answer');
      }

      const data = await response.json();
      setTestEvaluations(prev => ({
        ...prev,
        [questionId]: data
      }));
      
      return data;
    } catch (err) {
      setError(err.message);
      return null;
    } finally {
      setLoading(false);
    }
  };

  const handleTestAnswerChange = (questionId, value) => {
    setTestAnswers(prev => ({
      ...prev,
      [questionId]: value
    }));
  };

  const handleNextQuestion = async () => {
    const currentQuestion = testQuestions[currentQuestionIndex];
    const currentAnswer = testAnswers[currentQuestion.id] || '';
    
    if (currentAnswer.trim() && !testEvaluations[currentQuestion.id]) {
      await submitTestAnswer(currentQuestion.id, currentAnswer);
    }
    
    if (currentQuestionIndex < testQuestions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
    } else {
      // Last question - evaluate if not already evaluated
      if (currentAnswer.trim() && !testEvaluations[currentQuestion.id]) {
        await submitTestAnswer(currentQuestion.id, currentAnswer);
      }
      setTestCompleted(true);
    }
  };

  const handlePreviousQuestion = () => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex(currentQuestionIndex - 1);
    }
  };

  const calculateAverageScore = () => {
    const scores = Object.values(testEvaluations).map(evaluation => evaluation.score);
    if (scores.length === 0) return 0;
    return Math.round(scores.reduce((a, b) => a + b, 0) / scores.length);
  };

  const formatMatrix = (matrix, strategies) => {
    if (!matrix || !strategies) return null;
    
    return (
      <div className="overflow-x-auto my-4">
        <table className="border-collapse border-2 border-gray-800 mx-auto" style={{ tableLayout: 'fixed', width: 'auto' }}>
          <colgroup>
            <col style={{ width: '80px' }} />
            <col style={{ width: '80px' }} />
            {strategies[1].map((_, idx) => (
              <col key={idx} style={{ width: '120px' }} />
            ))}
          </colgroup>
          <thead>
            <tr>
              <th className="border border-gray-800 p-2"></th>
              <th className="border border-gray-800 p-2"></th>
              <th className="border border-gray-800 p-2 bg-blue-100 text-center" colSpan={strategies[1].length}>
                Player 2
              </th>
            </tr>
            <tr>
              <th className="border border-gray-800 p-2"></th>
              <th className="border border-gray-800 p-2"></th>
              {strategies[1].map((strategy, idx) => (
                <th key={idx} className="border border-gray-800 p-3 bg-blue-50 text-center" style={{ width: '120px' }}>
                  {strategy}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {strategies[0].map((strategy, i) => (
              <tr key={i}>
                {i === 0 && (
                  <th rowSpan={strategies[0].length} className="border border-gray-800 p-2 bg-green-100 align-middle text-center">
                    Player 1
                  </th>
                )}
                <th className="border border-gray-800 p-3 bg-green-50 text-center">
                  {strategy}
                </th>
                {strategies[1].map((_, j) => (
                  <td key={j} className="border border-gray-800 p-3 text-center" style={{ width: '120px' }}>
                    <div className="font-mono inline-block">
                      ({matrix[i][j][0]}, {matrix[i][j][1]})
                    </div>
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  };

  const resetSingleQuestion = () => {
    setQuestion(null);
    setAnswer('');
    setEvaluation(null);
    setError(null);
  };

  const resetTest = () => {
    setTestQuestions([]);
    setTestAnswers({});
    setTestEvaluations({});
    setCurrentQuestionIndex(0);
    setTestCompleted(false);
    setError(null);
  };

  const solveCustomQuestion = async () => {
    setLoading(true);
    setError(null);
    setCustomSolution(null);

    try {
      // Parse the custom input (expecting JSON format with payoff_matrix and strategies)
      const data = JSON.parse(customInput);
      
      if (!data.payoff_matrix || !data.strategies) {
        throw new Error('Input must contain payoff_matrix and strategies');
      }

      const response = await fetch('/api/questions/solve/nash', {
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
      // Extract text from PDF and try to parse as JSON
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

      // Try to parse as JSON
      const jsonData = JSON.parse(extractedText);
      
      if (!jsonData.payoff_matrix || !jsonData.strategies) {
        throw new Error('PDF must contain JSON with payoff_matrix and strategies');
      }

      // Set the input and solve
      setCustomInput(JSON.stringify(jsonData, null, 2));
      
      const response = await fetch('/api/questions/solve/nash', {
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
      a.download = `nash_test_${testQuestions.length}_questions.pdf`;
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
      a.download = `nash_test_${testQuestions.length}_questions_with_answers.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      setError('Failed to download test PDF with answers: ' + err.message);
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
        // Update test answer and evaluation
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

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 py-8 px-4">
      <div className="max-w-4xl mx-auto">
        <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
          <h1 className="text-3xl font-bold text-gray-800 mb-2">
            SmarTest - Nash Equilibrium
          </h1>
          <p className="text-gray-600">
            Practice identifying pure strategy Nash equilibria in game theory
          </p>
        </div>

        {/* Mode Selection */}
        {!question && testQuestions.length === 0 && !customSolution && (
          <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Mode
            </label>
            <div className="flex gap-4 flex-wrap">
              <button
                onClick={() => setMode('single')}
                className={`px-4 py-2 rounded-lg font-medium transition ${
                  mode === 'single'
                    ? 'bg-indigo-600 text-white'
                    : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                }`}
              >
                Single Question
              </button>
              <button
                onClick={() => setMode('test')}
                className={`px-4 py-2 rounded-lg font-medium transition ${
                  mode === 'test'
                    ? 'bg-indigo-600 text-white'
                    : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                }`}
              >
                Test Mode
              </button>
              <button
                onClick={() => setMode('custom')}
                className={`px-4 py-2 rounded-lg font-medium transition ${
                  mode === 'custom'
                    ? 'bg-indigo-600 text-white'
                    : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                }`}
              >
                Solve Custom Question
              </button>
            </div>
          </div>
        )}

        {/* Difficulty Selection */}
        {!question && testQuestions.length === 0 && (
          <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Difficulty Level
            </label>
            <select
              value={difficulty}
              onChange={(e) => setDifficulty(e.target.value)}
              className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 mb-2"
            >
              <option value="easy">Easy - 2x2 matrices only, simpler values (-2 to 5)</option>
              <option value="medium">Medium - 2x2 or 2x3 matrices, moderate values (-3 to 7)</option>
              <option value="hard">Hard - Up to 3x3 matrices, complex values (-5 to 10)</option>
            </select>
            <p className="text-xs text-gray-500 mt-1">
              {difficulty === 'easy' && 'Easy: Only 2x2 games with simple payoff values. Perfect for learning the basics.'}
              {difficulty === 'medium' && 'Medium: Mix of 2x2 and 2x3 matrices with moderate complexity. Good for practice.'}
              {difficulty === 'hard' && 'Hard: Can include 3x3 matrices with larger payoff ranges. More challenging analysis required.'}
            </p>
          </div>
        )}

        {/* Test Mode: Number of Questions */}
        {mode === 'test' && testQuestions.length === 0 && (
          <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Number of Questions (1-6)
            </label>
            <input
              type="number"
              min="1"
              max="6"
              value={numQuestions}
              onChange={(e) => setNumQuestions(Math.max(1, Math.min(6, parseInt(e.target.value) || 1)))}
              className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            />
          </div>
        )}

        {/* Generate Button */}
        {!question && testQuestions.length === 0 && (
          <div className="bg-white rounded-lg shadow-xl p-6 mb-6 text-center">
            <button
              onClick={mode === 'single' ? generateQuestion : generateTest}
              disabled={loading}
              className="bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-3 px-8 rounded-lg transition duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? 'Generating...' : mode === 'single' ? 'Generate New Question' : `Generate Test (${numQuestions} questions)`}
            </button>
          </div>
        )}

        {/* Error Message */}
        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-6">
            {error}
          </div>
        )}

        {/* Custom Question Mode */}
        {mode === 'custom' && !customSolution && (
          <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
            <h2 className="text-2xl font-bold text-gray-800 mb-4">Solve Custom Nash Equilibrium Question</h2>
            
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Enter your question data (JSON format)
              </label>
              <p className="text-xs text-gray-500 mb-2">
                Format: {`{"payoff_matrix": [[[1,2],[3,4]], [[5,6],[7,8]]], "strategies": [["S1","S2"], ["T1","T2"]]}`}
              </p>
              <textarea
                value={customInput}
                onChange={(e) => setCustomInput(e.target.value)}
                placeholder='{"payoff_matrix": [[[1,2],[3,4]], [[5,6],[7,8]]], "strategies": [["Strategy 1","Strategy 2"], ["Strategy A","Strategy B"]]}'
                rows="8"
                className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 font-mono text-sm"
              />
            </div>

            <div className="flex gap-4 items-center">
              <button
                onClick={solveCustomQuestion}
                disabled={loading || !customInput.trim()}
                className="bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-2 px-6 rounded-lg transition duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? 'Solving...' : 'Solve Question'}
              </button>
              
              <label className="bg-orange-600 hover:bg-orange-700 text-white font-medium py-2 px-4 rounded-lg transition duration-200 cursor-pointer">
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

              <button
                onClick={() => {
                  setMode('single');
                  setCustomInput('');
                  setError(null);
                }}
                className="text-gray-600 hover:text-gray-800 ml-auto"
              >
                Back
              </button>
            </div>
          </div>
        )}

        {/* Custom Question Solution */}
        {mode === 'custom' && customSolution && (
          <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-2xl font-bold text-gray-800">Solution</h2>
              <button
                onClick={() => {
                  setCustomSolution(null);
                  setCustomInput('');
                }}
                className="bg-indigo-600 hover:bg-indigo-700 text-white font-medium py-2 px-4 rounded-lg transition duration-200"
              >
                Solve Another
              </button>
            </div>

            <div className="bg-gradient-to-r from-green-50 to-blue-50 rounded-lg p-6 mb-4">
              <h3 className="text-xl font-bold text-gray-800 mb-4">
                {customSolution.has_pure_nash ? '✓ Nash Equilibrium Found' : '✗ No Nash Equilibrium'}
              </h3>

              {customSolution.has_pure_nash && (
                <div className="mb-4">
                  <h4 className="font-semibold text-gray-700 mb-2">Pure Strategy Nash Equilibria:</h4>
                  <ul className="space-y-2">
                    {customSolution.equilibria.map((eq, idx) => (
                      <li key={idx} className="text-gray-700">
                        <span className="font-mono">({eq.strategies[0]}, {eq.strategies[1]})</span>
                        {' → Payoffs: '}
                        <span className="font-mono">({eq.payoffs[0]}, {eq.payoffs[1]})</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="mt-4">
                <h4 className="font-semibold text-gray-700 mb-2">Explanation:</h4>
                <p className="text-gray-600">{customSolution.explanation}</p>
              </div>
            </div>
          </div>
        )}

        {/* Single Question Mode */}
        {mode === 'single' && question && (
          <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-2xl font-bold text-gray-800">Question</h2>
              <div className="flex gap-3">
                <button
                  onClick={() => downloadPDF(question.id)}
                  className="bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-lg transition duration-200 text-sm"
                >
                  Download PDF
                </button>
                <button
                  onClick={resetSingleQuestion}
                  className="text-gray-600 hover:text-gray-800 text-sm"
                >
                  New Question
                </button>
              </div>
            </div>

            {formatMatrix(question.data?.payoff_matrix, question.data?.strategies)}

            <div className="bg-gray-50 rounded-lg p-4 mb-4">
              <h3 className="font-semibold text-gray-800 mb-2">Questions:</h3>
              <ol className="list-decimal list-inside space-y-2 text-gray-700">
                <li>Does this game have a pure strategy Nash Equilibrium?</li>
                <li>If yes, identify all pure strategy Nash Equilibria.</li>
                <li>Justify your answer using the definition of Nash Equilibrium.</li>
              </ol>
            </div>

            {!evaluation && (
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Your Answer
                </label>
                <textarea
                  value={answer}
                  onChange={(e) => setAnswer(e.target.value)}
                  placeholder="Enter your answer here..."
                  rows="8"
                  className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                />
                <div className="flex gap-4 mt-4">
                  <button
                    onClick={submitAnswer}
                    disabled={loading || !answer.trim()}
                    className="bg-green-600 hover:bg-green-700 text-white font-bold py-2 px-6 rounded-lg transition duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {loading ? 'Evaluating...' : 'Submit Answer'}
                  </button>
                  
                  <div className="flex items-center gap-2">
                    <span className="text-gray-600">or</span>
                    <label className="bg-purple-600 hover:bg-purple-700 text-white font-bold py-2 px-6 rounded-lg transition duration-200 cursor-pointer">
                      Upload PDF Answer
                      <input
                        type="file"
                        accept=".pdf"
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
              </div>
            )}

            {evaluation && (
              <div className="mt-6">
                <div className={`rounded-lg p-4 mb-4 ${
                  evaluation.score >= 80 
                    ? 'bg-green-100 border-2 border-green-500' 
                    : evaluation.score >= 50 
                    ? 'bg-yellow-100 border-2 border-yellow-500' 
                    : 'bg-red-100 border-2 border-red-500'
                }`}>
                  <div className="flex items-center justify-between mb-2">
                    <h3 className="text-xl font-bold text-gray-800">Score</h3>
                    <span className="text-3xl font-bold text-gray-800">
                      {evaluation.score}%
                    </span>
                  </div>
                </div>

                <div className="bg-gray-50 rounded-lg p-4 mb-4">
                  <h3 className="font-semibold text-gray-800 mb-2">Feedback:</h3>
                  <ul className="space-y-2">
                    {evaluation.feedback?.map((fb, idx) => (
                      <li key={idx} className="text-gray-700">{fb}</li>
                    ))}
                  </ul>
                </div>

                <div className="bg-blue-50 rounded-lg p-4">
                  <h3 className="font-semibold text-gray-800 mb-2">Correct Answer:</h3>
                  <div className="text-gray-700 whitespace-pre-wrap">
                    {evaluation.correct_answer?.explanation || 'No explanation available'}
                  </div>
                </div>

                <button
                  onClick={resetSingleQuestion}
                  className="mt-4 bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-2 px-6 rounded-lg transition duration-200"
                >
                  Try Another Question
                </button>
              </div>
            )}
          </div>
        )}

        {/* Test Mode */}
        {mode === 'test' && testQuestions.length > 0 && (
          <>
            {!testCompleted ? (
              <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
                <div className="flex justify-between items-center mb-4">
                  <h2 className="text-2xl font-bold text-gray-800">
                    Question {currentQuestionIndex + 1} of {testQuestions.length}
                  </h2>
                  <div className="flex gap-3 flex-wrap">
                    <button
                      onClick={() => downloadPDF(testQuestions[currentQuestionIndex].id)}
                      className="bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-lg transition duration-200 text-sm"
                    >
                      Download Current
                    </button>
                    <button
                      onClick={downloadTestPDF}
                      className="bg-purple-600 hover:bg-purple-700 text-white font-medium py-2 px-4 rounded-lg transition duration-200 text-sm"
                    >
                      Download Test
                    </button>
                    <button
                      onClick={downloadTestWithAnswersPDF}
                      className="bg-green-600 hover:bg-green-700 text-white font-medium py-2 px-4 rounded-lg transition duration-200 text-sm"
                    >
                      Download with Answers
                    </button>
                    <button
                      onClick={resetTest}
                      className="text-gray-600 hover:text-gray-800 text-sm"
                    >
                      New Test
                    </button>
                  </div>
                </div>

                {/* Progress Bar */}
                <div className="mb-4">
                  <div className="w-full bg-gray-200 rounded-full h-2.5">
                    <div
                      className="bg-indigo-600 h-2.5 rounded-full transition-all"
                      style={{ width: `${((currentQuestionIndex + 1) / testQuestions.length) * 100}%` }}
                    ></div>
                  </div>
                </div>

                {(() => {
                  const currentQuestion = testQuestions[currentQuestionIndex];
                  const currentAnswer = testAnswers[currentQuestion.id] || '';
                  const currentEvaluation = testEvaluations[currentQuestion.id];

                  return (
                    <>
                      {formatMatrix(currentQuestion.data?.payoff_matrix, currentQuestion.data?.strategies)}

                      <div className="bg-gray-50 rounded-lg p-4 mb-4">
                        <h3 className="font-semibold text-gray-800 mb-2">Questions:</h3>
                        <ol className="list-decimal list-inside space-y-2 text-gray-700">
                          <li>Does this game have a pure strategy Nash Equilibrium?</li>
                          <li>If yes, identify all pure strategy Nash Equilibria.</li>
                          <li>Justify your answer using the definition of Nash Equilibrium.</li>
                        </ol>
                      </div>

                      {!currentEvaluation && (
                        <div className="mb-4">
                          <label className="block text-sm font-medium text-gray-700 mb-2">
                            Your Answer
                          </label>
                          <textarea
                            value={currentAnswer}
                            onChange={(e) => handleTestAnswerChange(currentQuestion.id, e.target.value)}
                            placeholder="Enter your answer here..."
                            rows="8"
                            className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
                          />
                          <div className="mt-3">
                            <label className="bg-orange-600 hover:bg-orange-700 text-white font-medium py-2 px-4 rounded-lg transition duration-200 cursor-pointer inline-block">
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
                          <div className="flex gap-4 mt-4">
                            <button
                              onClick={handlePreviousQuestion}
                              disabled={currentQuestionIndex === 0}
                              className="bg-gray-500 hover:bg-gray-600 text-white font-bold py-2 px-6 rounded-lg transition duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
                            >
                              Previous
                            </button>
                            <button
                              onClick={handleNextQuestion}
                              disabled={loading || !currentAnswer.trim()}
                              className="bg-green-600 hover:bg-green-700 text-white font-bold py-2 px-6 rounded-lg transition duration-200 disabled:opacity-50 disabled:cursor-not-allowed ml-auto"
                            >
                              {currentQuestionIndex === testQuestions.length - 1
                                ? 'Finish Test'
                                : 'Next Question'}
                            </button>
                          </div>
                        </div>
                      )}

                      {currentEvaluation && (
                        <div className="mt-6">
                          <div className={`rounded-lg p-4 mb-4 ${
                            currentEvaluation.score >= 80 
                              ? 'bg-green-100 border-2 border-green-500' 
                              : currentEvaluation.score >= 50 
                              ? 'bg-yellow-100 border-2 border-yellow-500' 
                              : 'bg-red-100 border-2 border-red-500'
                          }`}>
                            <div className="flex items-center justify-between mb-2">
                              <h3 className="text-xl font-bold text-gray-800">Score</h3>
                              <span className="text-3xl font-bold text-gray-800">
                                {currentEvaluation.score}%
                              </span>
                            </div>
                          </div>

                          <div className="bg-gray-50 rounded-lg p-4 mb-4">
                            <h3 className="font-semibold text-gray-800 mb-2">Feedback:</h3>
                            <ul className="space-y-2">
                              {currentEvaluation.feedback?.map((fb, idx) => (
                                <li key={idx} className="text-gray-700">{fb}</li>
                              ))}
                            </ul>
                          </div>

                          <div className="bg-blue-50 rounded-lg p-4 mb-4">
                            <h3 className="font-semibold text-gray-800 mb-2">Correct Answer:</h3>
                            <div className="text-gray-700 whitespace-pre-wrap">
                              {currentEvaluation.correct_answer?.explanation || 'No explanation available'}
                            </div>
                          </div>

                          <div className="flex gap-4">
                            <button
                              onClick={handlePreviousQuestion}
                              disabled={currentQuestionIndex === 0}
                              className="bg-gray-500 hover:bg-gray-600 text-white font-bold py-2 px-6 rounded-lg transition duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
                            >
                              Previous
                            </button>
                            <button
                              onClick={handleNextQuestion}
                              className="bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-2 px-6 rounded-lg transition duration-200 ml-auto"
                            >
                              {currentQuestionIndex === testQuestions.length - 1
                                ? 'View Results'
                                : 'Next Question'}
                            </button>
                          </div>
                        </div>
                      )}
                    </>
                  );
                })()}
              </div>
            ) : (
              <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
                <h2 className="text-3xl font-bold text-gray-800 mb-6 text-center">
                  Test Results
                </h2>

                {/* Average Score */}
                <div className="bg-gradient-to-r from-indigo-500 to-purple-600 rounded-lg p-6 mb-6 text-center text-white">
                  <h3 className="text-xl font-semibold mb-2">Average Score</h3>
                  <div className="text-5xl font-bold">
                    {calculateAverageScore()}%
                  </div>
                </div>

                {/* Individual Results */}
                <div className="space-y-4 mb-6">
                  {testQuestions.map((q, idx) => {
                    const evaluation = testEvaluations[q.id];
                    return (
                      <div key={q.id} className="border rounded-lg p-4">
                        <div className="flex justify-between items-center mb-2">
                          <h3 className="font-semibold text-gray-800">
                            Question {idx + 1}
                          </h3>
                          <span className={`px-3 py-1 rounded-full text-sm font-bold ${
                            evaluation?.score >= 80 
                              ? 'bg-green-100 text-green-800' 
                              : evaluation?.score >= 50 
                              ? 'bg-yellow-100 text-yellow-800' 
                              : 'bg-red-100 text-red-800'
                          }`}>
                            {evaluation?.score || 0}%
                          </span>
                        </div>
                        {formatMatrix(q.data?.payoff_matrix, q.data?.strategies)}
                        {evaluation && (
                          <div className="mt-4">
                            <div className="bg-gray-50 rounded-lg p-3 mb-2">
                              <h4 className="font-semibold text-sm text-gray-700 mb-1">Your Answer:</h4>
                              <p className="text-sm text-gray-600">{testAnswers[q.id]}</p>
                            </div>
                            <div className="bg-blue-50 rounded-lg p-3">
                              <h4 className="font-semibold text-sm text-gray-700 mb-1">Correct Answer:</h4>
                              <p className="text-sm text-gray-700 whitespace-pre-wrap">
                                {evaluation.correct_answer?.explanation || 'No explanation available'}
                              </p>
                            </div>
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>

                <button
                  onClick={resetTest}
                  className="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-3 px-6 rounded-lg transition duration-200"
                >
                  Start New Test
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}

export default NashEquilibriumApp;
