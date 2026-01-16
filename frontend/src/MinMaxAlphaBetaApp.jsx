import React, { useState } from "react";
import GameTree from "./GameTree";

export default function MinMaxAlphaBetaApp() {
  // Single question mode states
  const [question, setQuestion] = useState(null);
  const [rootValue, setRootValue] = useState("");
  const [visitedLeaves, setVisitedLeaves] = useState("");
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

  const generateQuestion = async () => {
    setLoading(true);
    setError(null);
    setEvaluation(null);
    setRootValue("");
    setVisitedLeaves("");

    try {
      const res = await fetch("/api/questions/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ type: "minmax_alpha_beta" }),
      });

      if (!res.ok) throw new Error();

      const data = await res.json();
      setQuestion(data);
    } catch {
      setError("Failed to generate question.");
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
        const res = await fetch("/api/questions/generate", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ type: "minmax_alpha_beta" }),
        });

        if (!res.ok) throw new Error(`Failed to generate question ${i + 1}`);

        const data = await res.json();
        questions.push(data);
      }
      
      setTestQuestions(questions);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const evaluateAnswer = async () => {
    if (!question) return;

    setLoading(true);
    setError(null);

    try {
      const res = await fetch("/api/evaluate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question_id: question.id,
          answer: {
            root_value: Number(rootValue),
            visited_leaves: Number(visitedLeaves),
          },
        }),
      });

      if (!res.ok) throw new Error();

      const data = await res.json();
      setEvaluation(data);
    } catch {
      setError("Failed to evaluate answer.");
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

  const submitTestAnswer = async (questionId, answerData) => {
    if (!answerData.root_value || !answerData.visited_leaves) {
      setError('Please enter both values');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const res = await fetch("/api/evaluate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question_id: questionId,
          answer: answerData,
        }),
      });

      if (!res.ok) throw new Error('Failed to evaluate answer');

      const data = await res.json();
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

  const handleTestAnswerChange = (questionId, field, value) => {
    setTestAnswers(prev => ({
      ...prev,
      [questionId]: {
        ...(prev[questionId] || {}),
        [field]: value
      }
    }));
  };

  const handleNextQuestion = async () => {
    const currentQuestion = testQuestions[currentQuestionIndex];
    const currentAnswer = testAnswers[currentQuestion.id] || {};
    
    if (currentAnswer.root_value && currentAnswer.visited_leaves && !testEvaluations[currentQuestion.id]) {
      await submitTestAnswer(currentQuestion.id, {
        root_value: Number(currentAnswer.root_value),
        visited_leaves: Number(currentAnswer.visited_leaves)
      });
    }
    
    if (currentQuestionIndex < testQuestions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
    } else {
      if (currentAnswer.root_value && currentAnswer.visited_leaves && !testEvaluations[currentQuestion.id]) {
        await submitTestAnswer(currentQuestion.id, {
          root_value: Number(currentAnswer.root_value),
          visited_leaves: Number(currentAnswer.visited_leaves)
        });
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
    const evaluations = Object.values(testEvaluations);
    if (evaluations.length === 0) return 0;
    const correctCount = evaluations.filter(e => e.is_correct).length;
    return Math.round((correctCount / evaluations.length) * 100);
  };

  const resetSingleQuestion = () => {
    setQuestion(null);
    setRootValue('');
    setVisitedLeaves('');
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
      // Parse the custom input (expecting JSON format with tree and root_id)
      const data = JSON.parse(customInput);
      
      if (!data.tree || !data.root_id) {
        throw new Error('Input must contain tree and root_id');
      }

      const response = await fetch('/api/questions/solve/minmax', {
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
      
      if (!jsonData.tree || !jsonData.root_id) {
        throw new Error('PDF must contain JSON with tree and root_id');
      }

      // Set the input and solve
      setCustomInput(JSON.stringify(jsonData, null, 2));
      
      const response = await fetch('/api/questions/solve/minmax', {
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
      a.download = `minmax_test_${testQuestions.length}_questions.pdf`;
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
      a.download = `minmax_test_${testQuestions.length}_questions_with_answers.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      setError('Failed to download test PDF with answers: ' + err.message);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 py-8 px-4">
      <div className="max-w-5xl mx-auto">

        {/* HEADER */}
        <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
          <h1 className="text-3xl font-bold text-gray-800 mb-2">
            SmarTest – MinMax + Alpha-Beta
          </h1>
          <p className="text-gray-600">
            Practice MinMax with Alpha–Beta pruning (left-to-right traversal)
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

        {/* GENERATE */}
        {!question && testQuestions.length === 0 && (
          <div className="bg-white rounded-lg shadow-xl p-6 mb-6 text-center">
            <button
              onClick={mode === 'single' ? generateQuestion : generateTest}
              disabled={loading}
              className="bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-3 px-8 rounded-lg transition disabled:opacity-50"
            >
              {loading ? "Generating..." : mode === 'single' ? 'Generate Question' : `Generate Test (${numQuestions} questions)`}
            </button>
          </div>
        )}

        {/* ERROR */}
        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-6">
            {error}
          </div>
        )}

        {/* Custom Question Mode */}
        {mode === 'custom' && !customSolution && (
          <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
            <h2 className="text-2xl font-bold text-gray-800 mb-4">Solve Custom MinMax + Alpha-Beta Question</h2>
            
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Enter your question data (JSON format)
              </label>
              <p className="text-xs text-gray-500 mb-2">
                Format: {`{"tree": {"node1": {"value": null, "children": ["node2", "node3"], "type": "max"}, ...}, "root_id": "node1"}`}
              </p>
              <textarea
                value={customInput}
                onChange={(e) => setCustomInput(e.target.value)}
                placeholder='{"tree": {"root": {"value": null, "children": ["A", "B"], "type": "max"}, "A": {"value": 3, "children": [], "type": "min"}, "B": {"value": 5, "children": [], "type": "min"}}, "root_id": "root"}'
                rows="10"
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

            <div className="bg-gradient-to-r from-green-50 to-blue-50 rounded-lg p-6">
              <h3 className="text-xl font-bold text-gray-800 mb-4">MinMax + Alpha-Beta Result</h3>

              <div className="space-y-3">
                <div className="flex items-center gap-3">
                  <span className="font-semibold text-gray-700">Root Value:</span>
                  <span className="text-2xl font-bold text-indigo-600">{customSolution.root_value}</span>
                </div>

                <div className="flex items-center gap-3">
                  <span className="font-semibold text-gray-700">Visited Leaves:</span>
                  <span className="text-2xl font-bold text-green-600">{customSolution.visited_leaves}</span>
                </div>
              </div>

              <div className="mt-4 p-3 bg-blue-50 rounded">
                <p className="text-sm text-gray-600">
                  The MinMax algorithm with Alpha-Beta pruning has been applied to compute the optimal value.
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Single Question Mode */}
        {mode === 'single' && question && (
          <>
            <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-xl font-semibold text-gray-800">
                  Question
                </h3>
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
              <p className="text-gray-700 whitespace-pre-wrap">
                {question.text}
              </p>
            </div>

            {/* GAME TREE */}
            {question.data && question.data.tree && (
              <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
                <GameTree
                  tree={question.data.tree.tree}
                  rootId={question.data.tree.root_id}
                />
              </div>
            )}

            {/* ANSWER */}
            {!evaluation && (
              <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
                <h3 className="text-xl font-semibold text-gray-800 mb-4">
                  Your Answer
                </h3>

                <div className="mb-4">
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Root Value
                  </label>
                  <input
                    type="number"
                    value={rootValue}
                    onChange={(e) => setRootValue(e.target.value)}
                    className="w-full px-3 py-2 border rounded-md"
                  />
                </div>

                <div className="mb-6">
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Visited Leaves
                  </label>
                  <input
                    type="number"
                    value={visitedLeaves}
                    onChange={(e) => setVisitedLeaves(e.target.value)}
                    className="w-full px-3 py-2 border rounded-md"
                  />
                </div>

                <div className="flex gap-4">
                  <button
                    onClick={evaluateAnswer}
                    disabled={loading}
                    className="bg-green-600 hover:bg-green-700 text-white font-bold py-2 px-6 rounded-lg transition disabled:opacity-50"
                  >
                    {loading ? "Evaluating..." : "Submit Answer"}
                  </button>
                  
                  <div className="flex items-center gap-2">
                    <span className="text-gray-600">or</span>
                    <label className="bg-purple-600 hover:bg-purple-700 text-white font-bold py-2 px-6 rounded-lg transition cursor-pointer">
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

            {/* RESULT */}
            {evaluation && (
              <div
                className={`rounded-lg shadow-xl p-6 mb-6 ${
                  evaluation.is_correct
                    ? "bg-green-100 border-2 border-green-500"
                    : "bg-red-100 border-2 border-red-500"
                }`}
              >
                <h3 className="text-2xl font-bold mb-4">
                  {evaluation.is_correct ? "Correct ✅" : "Incorrect ❌"}
                </h3>

                <div className="bg-white rounded-lg p-4">
                  <p><b>Root value:</b> {evaluation.correct_answer.root_value}</p>
                  <p><b>Visited leaves:</b> {evaluation.correct_answer.visited_leaves}</p>
                </div>

                <button
                  onClick={resetSingleQuestion}
                  className="mt-4 bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-2 px-6 rounded-lg"
                >
                  Try Another Question
                </button>
              </div>
            )}
          </>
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
                  const currentAnswer = testAnswers[currentQuestion.id] || {};
                  const currentEvaluation = testEvaluations[currentQuestion.id];

                  return (
                    <>
                      <p className="text-gray-700 whitespace-pre-wrap mb-4">
                        {currentQuestion.text}
                      </p>

                      {/* GAME TREE */}
                      {currentQuestion.data && currentQuestion.data.tree && (
                        <div className="mb-6">
                          <GameTree
                            tree={currentQuestion.data.tree.tree}
                            rootId={currentQuestion.data.tree.root_id}
                          />
                        </div>
                      )}

                      {!currentEvaluation && (
                        <div className="mb-4">
                          <div className="mb-4">
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                              Root Value
                            </label>
                            <input
                              type="number"
                              value={currentAnswer.root_value || ''}
                              onChange={(e) => handleTestAnswerChange(currentQuestion.id, 'root_value', e.target.value)}
                              className="w-full px-3 py-2 border rounded-md"
                            />
                          </div>

                          <div className="mb-4">
                            <label className="block text-sm font-medium text-gray-700 mb-1">
                              Visited Leaves
                            </label>
                            <input
                              type="number"
                              value={currentAnswer.visited_leaves || ''}
                              onChange={(e) => handleTestAnswerChange(currentQuestion.id, 'visited_leaves', e.target.value)}
                              className="w-full px-3 py-2 border rounded-md"
                            />
                          </div>

                          <div className="mb-6">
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
                              disabled={loading || !currentAnswer.root_value || !currentAnswer.visited_leaves}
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
                            currentEvaluation.is_correct
                              ? 'bg-green-100 border-2 border-green-500' 
                              : 'bg-red-100 border-2 border-red-500'
                          }`}>
                            <div className="flex items-center justify-between mb-2">
                              <h3 className="text-xl font-bold text-gray-800">
                                {currentEvaluation.is_correct ? "Correct ✅" : "Incorrect ❌"}
                              </h3>
                            </div>
                          </div>

                          <div className="bg-white rounded-lg p-4 mb-4">
                            <p><b>Root value:</b> {currentEvaluation.correct_answer.root_value}</p>
                            <p><b>Visited leaves:</b> {currentEvaluation.correct_answer.visited_leaves}</p>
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
                    const answer = testAnswers[q.id] || {};
                    return (
                      <div key={q.id} className="border rounded-lg p-4">
                        <div className="flex justify-between items-center mb-2">
                          <h3 className="font-semibold text-gray-800">
                            Question {idx + 1}
                          </h3>
                          <span className={`px-3 py-1 rounded-full text-sm font-bold ${
                            evaluation?.is_correct
                              ? 'bg-green-100 text-green-800' 
                              : 'bg-red-100 text-red-800'
                          }`}>
                            {evaluation?.is_correct ? 'Correct' : 'Incorrect'}
                          </span>
                        </div>
                        {evaluation && (
                          <div className="mt-4">
                            <div className="bg-gray-50 rounded-lg p-3 mb-2">
                              <h4 className="font-semibold text-sm text-gray-700 mb-1">Your Answer:</h4>
                              <p className="text-sm text-gray-600">
                                Root: {answer.root_value}, Leaves: {answer.visited_leaves}
                              </p>
                            </div>
                            <div className="bg-blue-50 rounded-lg p-3">
                              <h4 className="font-semibold text-sm text-gray-700 mb-1">Correct Answer:</h4>
                              <p className="text-sm text-gray-700">
                                Root: {evaluation.correct_answer.root_value}, Leaves: {evaluation.correct_answer.visited_leaves}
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
