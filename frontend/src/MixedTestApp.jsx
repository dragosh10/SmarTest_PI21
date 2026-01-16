import React, { useState } from 'react';
import GameTree from './GameTree';

function MixedTestApp() {
  // Configuration states
  const [nashCount, setNashCount] = useState(2);
  const [minmaxCount, setMinmaxCount] = useState(2);
  const [cspCount, setCspCount] = useState(2);
  const [strategyCount, setStrategyCount] = useState(2);
  const [qlearningCount, setQlearningCount] = useState(2);
  const [perceptronCount, setPerceptronCount] = useState(2);
  const [valueIterationCount, setValueIterationCount] = useState(2);
  const [difficulty, setDifficulty] = useState('medium');
  
  // Test states
  const [testQuestions, setTestQuestions] = useState([]);
  const [testAnswers, setTestAnswers] = useState({});
  const [testEvaluations, setTestEvaluations] = useState({});
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [testCompleted, setTestCompleted] = useState(false);
  const [testStarted, setTestStarted] = useState(false);
  
  // Common states
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const getTotalQuestions = () => {
    return nashCount + minmaxCount + cspCount + strategyCount + qlearningCount + perceptronCount + valueIterationCount;
  };

  const generateMixedTest = async () => {
    setLoading(true);
    setError(null);
    setTestQuestions([]);
    setTestAnswers({});
    setTestEvaluations({});
    setCurrentQuestionIndex(0);
    setTestCompleted(false);
    
    try {
      const questions = [];
      
      // Generate Nash questions
      for (let i = 0; i < nashCount; i++) {
        const response = await fetch('/api/questions/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            type: 'nash_equilibrium',
            difficulty: difficulty
          }),
        });

        if (!response.ok) throw new Error(`Failed to generate Nash question ${i + 1}`);
        const data = await response.json();
        questions.push({ ...data, questionType: 'nash_equilibrium' });
      }
      
      // Generate MinMax questions
      for (let i = 0; i < minmaxCount; i++) {
        const response = await fetch('/api/questions/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ type: 'minmax_alpha_beta' }),
        });

        if (!response.ok) throw new Error(`Failed to generate MinMax question ${i + 1}`);
        const data = await response.json();
        questions.push({ ...data, questionType: 'minmax_alpha_beta' });
      }
      
      // Generate CSP questions
      for (let i = 0; i < cspCount; i++) {
        const response = await fetch('/api/questions/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            type: 'backtracking_csp',
            difficulty: difficulty
          }),
        });

        if (!response.ok) throw new Error(`Failed to generate CSP question ${i + 1}`);
        const data = await response.json();
        questions.push({ ...data, questionType: 'backtracking_csp' });
      }
      
      // Generate Strategy Selection questions
      for (let i = 0; i < strategyCount; i++) {
        const response = await fetch('/api/questions/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            type: 'problem_strategy_selection',
            difficulty: difficulty
          }),
        });

        if (!response.ok) throw new Error(`Failed to generate Strategy Selection question ${i + 1}`);
        const data = await response.json();
        questions.push({ ...data, questionType: 'problem_strategy_selection' });
      }
      
      // Generate Q-Learning questions
      for (let i = 0; i < qlearningCount; i++) {
        const response = await fetch('/api/questions/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            type: 'q_learning',
            difficulty: difficulty
          }),
        });

        if (!response.ok) throw new Error(`Failed to generate Q-Learning question ${i + 1}`);
        const data = await response.json();
        questions.push({ ...data, questionType: 'q_learning' });
      }
      
      // Generate Perceptron questions
      for (let i = 0; i < perceptronCount; i++) {
        const response = await fetch('/api/questions/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            type: 'perceptron',
            difficulty: difficulty
          }),
        });

        if (!response.ok) throw new Error(`Failed to generate Perceptron question ${i + 1}`);
        const data = await response.json();
        questions.push({ ...data, questionType: 'perceptron' });
      }
      
      // Generate Value Iteration questions
      for (let i = 0; i < valueIterationCount; i++) {
        const response = await fetch('/api/questions/generate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            type: 'value_iteration',
            difficulty: difficulty
          }),
        });

        if (!response.ok) throw new Error(`Failed to generate Value Iteration question ${i + 1}`);
        const data = await response.json();
        questions.push({ ...data, questionType: 'value_iteration' });
      }
      
      // Shuffle questions for variety
      const shuffled = questions.sort(() => Math.random() - 0.5);
      setTestQuestions(shuffled);
      setTestStarted(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerChange = (questionId, value) => {
    setTestAnswers(prev => ({
      ...prev,
      [questionId]: value
    }));
  };

  const handleMinMaxAnswerChange = (questionId, field, value) => {
    setTestAnswers(prev => ({
      ...prev,
      [questionId]: {
        ...(prev[questionId] || {}),
        [field]: value
      }
    }));
  };

  const submitAnswer = async (question, answer) => {
    setLoading(true);
    setError(null);

    try {
      let response;
      
      if (question.questionType === 'minmax_alpha_beta') {
        // MinMax evaluation
        response = await fetch('/api/evaluate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            question_id: question.id,
            answer: {
              root_value: Number(answer.root_value),
              visited_leaves: Number(answer.visited_leaves)
            }
          }),
        });
      } else {
        // Nash or CSP evaluation
        response = await fetch('/api/evaluate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            question_id: question.id,
            answer: answer
          }),
        });
      }

      if (!response.ok) throw new Error('Failed to evaluate answer');

      const data = await response.json();
      setTestEvaluations(prev => ({
        ...prev,
        [question.id]: data
      }));
      
      return data;
    } catch (err) {
      setError(err.message);
      return null;
    } finally {
      setLoading(false);
    }
  };

  const handleNextQuestion = async () => {
    const currentQuestion = testQuestions[currentQuestionIndex];
    const currentAnswer = testAnswers[currentQuestion.id];
    
    // Submit if answer exists and not yet evaluated
    if (currentAnswer && !testEvaluations[currentQuestion.id]) {
      await submitAnswer(currentQuestion, currentAnswer);
    }
    
    if (currentQuestionIndex < testQuestions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
    } else {
      if (currentAnswer && !testEvaluations[currentQuestion.id]) {
        await submitAnswer(currentQuestion, currentAnswer);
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
    
    const totalScore = evaluations.reduce((sum, evaluation) => {
      if (evaluation.score !== undefined) {
        return sum + evaluation.score;
      } else if (evaluation.is_correct !== undefined) {
        return sum + (evaluation.is_correct ? 100 : 0);
      }
      return sum;
    }, 0);
    
    return Math.round(totalScore / evaluations.length);
  };

  const resetTest = () => {
    setTestQuestions([]);
    setTestAnswers({});
    setTestEvaluations({});
    setCurrentQuestionIndex(0);
    setTestCompleted(false);
    setTestStarted(false);
    setError(null);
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
      a.download = `mixed_test_${testQuestions.length}_questions.pdf`;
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
      a.download = `mixed_test_${testQuestions.length}_questions_with_answers.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      setError('Failed to download test PDF with answers: ' + err.message);
    }
  };

  const uploadPDFAnswer = async (questionId, pdfFile) => {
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
      
      // Update test answer and evaluation
      setTestAnswers(prev => ({
        ...prev,
        [questionId]: data.extracted_answer
      }));
      setTestEvaluations(prev => ({
        ...prev,
        [questionId]: data
      }));
    } catch (err) {
      setError('Failed to upload PDF: ' + err.message);
    } finally {
      setLoading(false);
    }
  };

  const renderQuestionContent = (question) => {
    if (question.questionType === 'nash_equilibrium') {
      return renderNashQuestion(question);
    } else if (question.questionType === 'minmax_alpha_beta') {
      return renderMinMaxQuestion(question);
    } else if (question.questionType === 'backtracking_csp') {
      return renderCSPQuestion(question);
    } else if (question.questionType === 'problem_strategy_selection') {
      return renderStrategyQuestion(question);
    } else if (question.questionType === 'q_learning') {
      return null; // Q-Learning questions are text-only
    } else if (question.questionType === 'perceptron') {
      return null; // Perceptron questions are text-only
    } else if (question.questionType === 'value_iteration') {
      return null; // Value Iteration questions are text-only
    }
    return null;
  };

  const renderNashQuestion = (question) => {
    const strategies = question.data?.strategies;
    const matrix = question.data?.payoff_matrix;
    
    if (!strategies || !matrix) return null;
    
    const rows = strategies[0].length;
    const cols = strategies[1].length;
    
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
              <th className="border border-gray-800 p-2 bg-blue-100 text-center" colSpan={cols}>
                Player 2
              </th>
            </tr>
            <tr>
              <th className="border border-gray-800 p-2"></th>
              <th className="border border-gray-800 p-2"></th>
              {strategies[1].map((strategy, idx) => (
                <th key={idx} className="border border-gray-800 p-3 bg-blue-50 text-center">
                  {strategy}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {strategies[0].map((strategy, i) => (
              <tr key={i}>
                {i === 0 && (
                  <th rowSpan={rows} className="border border-gray-800 p-2 bg-green-100 align-middle text-center">
                    Player 1
                  </th>
                )}
                <th className="border border-gray-800 p-3 bg-green-50 text-center">
                  {strategy}
                </th>
                {strategies[1].map((_, j) => (
                  <td key={j} className="border border-gray-800 p-3 text-center">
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

  const renderMinMaxQuestion = (question) => {
    return (
      <div className="my-4">
        {question.data && question.data.tree && (
          <GameTree
            tree={question.data.tree.tree}
            rootId={question.data.tree.root_id}
          />
        )}
      </div>
    );
  };

  const renderCSPQuestion = (question) => {
    const { variables, domains, constraints, partial_assignment, optimization } = question.data || {};
    
    if (!variables) return null;
    
    const optNames = {
      'FC': 'Forward Checking (FC)',
      'MRV': 'Minimum Remaining Values (MRV)',
      'AC-3': 'AC-3'
    };
    
    return (
      <div className="space-y-4 my-4">
        <div className="bg-blue-50 rounded-lg p-4">
          <h4 className="font-semibold text-gray-800 mb-2">Variabile:</h4>
          <p className="text-gray-700">{variables.join(', ')}</p>
        </div>

        <div className="bg-green-50 rounded-lg p-4">
          <h4 className="font-semibold text-gray-800 mb-2">Domenii:</h4>
          <div className="space-y-1">
            {variables.map((varName, idx) => (
              <div key={idx} className="text-gray-700">
                <span className="font-mono font-semibold">{varName}</span>: {JSON.stringify(domains[varName])}
              </div>
            ))}
          </div>
        </div>

        <div className="bg-yellow-50 rounded-lg p-4">
          <h4 className="font-semibold text-gray-800 mb-2">Constrângeri:</h4>
          <div className="space-y-1">
            {constraints.map((constraint, idx) => (
              <div key={idx} className="text-gray-700 font-mono">
                {constraint.var1} {constraint.type} {constraint.var2}
              </div>
            ))}
          </div>
        </div>

        <div className="bg-purple-50 rounded-lg p-4">
          <h4 className="font-semibold text-gray-800 mb-2">Asignare parțială:</h4>
          <div className="space-y-1">
            {Object.entries(partial_assignment).map(([varName, value], idx) => (
              <div key={idx} className="text-gray-700 font-mono">
                {varName} = {value}
              </div>
            ))}
          </div>
        </div>

        <div className="bg-indigo-50 rounded-lg p-4">
          <h4 className="font-semibold text-gray-800 mb-2">Optimizare:</h4>
          <p className="text-gray-700">{optNames[optimization] || optimization}</p>
        </div>
      </div>
    );
  };

  const renderStrategyQuestion = (question) => {
    const { problem_name_ro, problem_name, problem_description_ro, problem_description, instance } = question.data || {};
    
    return (
      <div className="space-y-4 my-4">
        <div className="bg-blue-50 rounded-lg p-4">
          <h4 className="font-semibold text-gray-800 mb-2">Problem:</h4>
          <p className="text-gray-700 font-semibold">{problem_name_ro || problem_name}</p>
          {(problem_description_ro || problem_description) && (
            <p className="text-gray-600 mt-2">{problem_description_ro || problem_description}</p>
          )}
        </div>
        
        {instance && (
          <div className="bg-green-50 rounded-lg p-4">
            <h4 className="font-semibold text-gray-800 mb-2">Instance:</h4>
            <p className="text-gray-700 font-mono text-sm whitespace-pre-wrap">{instance}</p>
          </div>
        )}
      </div>
    );
  };

  const renderAnswerInput = (question) => {
    const currentAnswer = testAnswers[question.id];
    const currentEvaluation = testEvaluations[question.id];

    if (currentEvaluation) {
      return renderEvaluation(question, currentEvaluation);
    }

    if (question.questionType === 'minmax_alpha_beta') {
      return (
        <div className="mb-4">
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Root Value
            </label>
            <input
              type="number"
              value={currentAnswer?.root_value || ''}
              onChange={(e) => handleMinMaxAnswerChange(question.id, 'root_value', e.target.value)}
              className="w-full px-3 py-2 border rounded-md"
            />
          </div>
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Visited Leaves
            </label>
            <input
              type="number"
              value={currentAnswer?.visited_leaves || ''}
              onChange={(e) => handleMinMaxAnswerChange(question.id, 'visited_leaves', e.target.value)}
              className="w-full px-3 py-2 border rounded-md"
            />
          </div>
          <div className="mb-4">
            <label className="bg-orange-600 hover:bg-orange-700 text-white font-medium py-2 px-4 rounded-lg transition duration-200 cursor-pointer inline-block">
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
      );
    } else {
      return (
        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Your Answer
          </label>
          <textarea
            value={currentAnswer || ''}
            onChange={(e) => handleAnswerChange(question.id, e.target.value)}
            placeholder="Enter your answer here..."
            rows="6"
            className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 font-mono"
          />
          <div className="mt-3">
            <label className="bg-orange-600 hover:bg-orange-700 text-white font-medium py-2 px-4 rounded-lg transition duration-200 cursor-pointer inline-block">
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
      );
    }
  };

  const renderEvaluation = (question, evaluation) => {
    const getScoreDisplay = () => {
      if (evaluation.score !== undefined) {
        return `${evaluation.score}%`;
      } else if (evaluation.is_correct !== undefined) {
        return evaluation.is_correct ? '100%' : '0%';
      }
      return 'N/A';
    };

    const isCorrect = evaluation.score >= 80 || evaluation.is_correct === true;

    return (
      <div className="mt-6">
        <div className={`rounded-lg p-4 mb-4 ${
          isCorrect
            ? 'bg-green-100 border-2 border-green-500' 
            : 'bg-red-100 border-2 border-red-500'
        }`}>
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-xl font-bold text-gray-800">
              {isCorrect ? 'Correct ✅' : 'Incorrect ❌'}
            </h3>
            <span className="text-3xl font-bold text-gray-800">
              {getScoreDisplay()}
            </span>
          </div>
        </div>

        {evaluation.feedback && (
          <div className="bg-gray-50 rounded-lg p-4 mb-4">
            <h3 className="font-semibold text-gray-800 mb-2">Feedback:</h3>
            <ul className="space-y-2">
              {evaluation.feedback.map((fb, idx) => (
                <li key={idx} className="text-gray-700">{fb}</li>
              ))}
            </ul>
          </div>
        )}

        {evaluation.correct_answer && (
          <div className="bg-blue-50 rounded-lg p-4">
            <h3 className="font-semibold text-gray-800 mb-2">Correct Answer:</h3>
            {question.questionType === 'minmax_alpha_beta' ? (
              <div className="text-gray-700">
                <p><b>Root value:</b> {evaluation.correct_answer.root_value}</p>
                <p><b>Visited leaves:</b> {evaluation.correct_answer.visited_leaves}</p>
              </div>
            ) : question.questionType === 'backtracking_csp' ? (
              <div className="text-gray-700 font-mono">
                {Object.entries(evaluation.correct_answer?.assignment || {}).map(([varName, val]) => (
                  <div key={varName}>{varName} = {val}</div>
                ))}
              </div>
            ) : question.questionType === 'problem_strategy_selection' ? (
              <div className="text-gray-700">
                <p><b>Strategy:</b> {evaluation.correct_answer.strategy || evaluation.correct_answer.strategy_ro}</p>
                <p className="mt-2"><b>Reasoning:</b></p>
                <p className="whitespace-pre-wrap">{evaluation.correct_answer.reasoning_ro || evaluation.correct_answer.reasoning}</p>
              </div>
            ) : question.questionType === 'q_learning' ? (
              <div className="text-gray-700">
                <p><b>New Q(s,a) value:</b> {evaluation.correct_answer.q_new}</p>
                <p className="mt-2"><b>Calculation:</b> {evaluation.correct_answer.calculation_ro || evaluation.correct_answer.calculation}</p>
                <p className="mt-2"><b>Explanation:</b></p>
                <p className="whitespace-pre-wrap">{evaluation.correct_answer.explanation_ro || evaluation.correct_answer.explanation}</p>
              </div>
            ) : question.questionType === 'perceptron' ? (
              <div className="text-gray-700">
                <p><b>Output:</b> {evaluation.correct_answer.output}</p>
                <p className="mt-2"><b>Weighted Sum:</b> {evaluation.correct_answer.weighted_sum}</p>
                <p className="mt-2"><b>Calculation:</b> {evaluation.correct_answer.calculation_ro || evaluation.correct_answer.calculation}</p>
                <p className="mt-2"><b>Explanation:</b></p>
                <p className="whitespace-pre-wrap">{evaluation.correct_answer.explanation_ro || evaluation.correct_answer.explanation}</p>
              </div>
            ) : question.questionType === 'value_iteration' ? (
              <div className="text-gray-700">
                <p><b>U(s):</b> {evaluation.correct_answer.utility}</p>
                <p className="mt-2"><b>Optimal Action:</b> {evaluation.correct_answer.max_action}</p>
                <p className="mt-2"><b>Calculation:</b> {evaluation.correct_answer.calculation_ro || evaluation.correct_answer.calculation}</p>
                <p className="mt-2"><b>Explanation:</b></p>
                <p className="whitespace-pre-wrap">{evaluation.correct_answer.explanation_ro || evaluation.correct_answer.explanation}</p>
              </div>
            ) : (
              <div className="text-gray-700 whitespace-pre-wrap">
                {evaluation.correct_answer?.explanation || 'No explanation available'}
              </div>
            )}
          </div>
        )}
      </div>
    );
  };

  const getQuestionTypeLabel = (type) => {
    switch(type) {
      case 'nash_equilibrium': return 'Nash Equilibrium';
      case 'minmax_alpha_beta': return 'MinMax + Alpha-Beta';
      case 'backtracking_csp': return 'Backtracking CSP';
      case 'problem_strategy_selection': return 'Problem Strategy Selection';
      case 'q_learning': return 'Q-Learning';
      case 'perceptron': return 'Perceptron';
      case 'value_iteration': return 'Value Iteration';
      default: return 'Unknown';
    }
  };

  const canProceed = (question, answer) => {
    if (!answer) return false;
    
    if (question.questionType === 'minmax_alpha_beta') {
      return answer.root_value && answer.visited_leaves;
    }
    return typeof answer === 'string' && answer.trim();
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 to-pink-100 py-8 px-4">
      <div className="max-w-4xl mx-auto">
        <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
          <h1 className="text-3xl font-bold text-gray-800 mb-2">
            SmarTest - Mixed Test Mode
          </h1>
          <p className="text-gray-600">
            Combine questions from all topics for comprehensive practice
          </p>
        </div>

        {/* Configuration */}
        {!testStarted && (
          <>
            <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
              <h2 className="text-xl font-bold text-gray-800 mb-4">Configure Your Test</h2>
              
              <div className="space-y-4">
                <div>
                  <label className="flex items-center justify-between text-sm font-medium text-gray-700 mb-2">
                    <span>Nash Equilibrium Questions</span>
                    <span className="text-indigo-600 font-bold">{nashCount}</span>
                  </label>
                  <input
                    type="range"
                    min="0"
                    max="6"
                    value={nashCount}
                    onChange={(e) => setNashCount(parseInt(e.target.value))}
                    className="w-full"
                  />
                </div>

                <div>
                  <label className="flex items-center justify-between text-sm font-medium text-gray-700 mb-2">
                    <span>MinMax + Alpha-Beta Questions</span>
                    <span className="text-indigo-600 font-bold">{minmaxCount}</span>
                  </label>
                  <input
                    type="range"
                    min="0"
                    max="6"
                    value={minmaxCount}
                    onChange={(e) => setMinmaxCount(parseInt(e.target.value))}
                    className="w-full"
                  />
                </div>

                <div>
                  <label className="flex items-center justify-between text-sm font-medium text-gray-700 mb-2">
                    <span>Backtracking CSP Questions</span>
                    <span className="text-indigo-600 font-bold">{cspCount}</span>
                  </label>
                  <input
                    type="range"
                    min="0"
                    max="6"
                    value={cspCount}
                    onChange={(e) => setCspCount(parseInt(e.target.value))}
                    className="w-full"
                  />
                </div>

                <div>
                  <label className="flex items-center justify-between text-sm font-medium text-gray-700 mb-2">
                    <span>Problem Strategy Selection Questions</span>
                    <span className="text-indigo-600 font-bold">{strategyCount}</span>
                  </label>
                  <input
                    type="range"
                    min="0"
                    max="6"
                    value={strategyCount}
                    onChange={(e) => setStrategyCount(parseInt(e.target.value))}
                    className="w-full"
                  />
                </div>

                <div>
                  <label className="flex items-center justify-between text-sm font-medium text-gray-700 mb-2">
                    <span>Q-Learning Questions</span>
                    <span className="text-indigo-600 font-bold">{qlearningCount}</span>
                  </label>
                  <input
                    type="range"
                    min="0"
                    max="6"
                    value={qlearningCount}
                    onChange={(e) => setQlearningCount(parseInt(e.target.value))}
                    className="w-full"
                  />
                </div>

                <div>
                  <label className="flex items-center justify-between text-sm font-medium text-gray-700 mb-2">
                    <span>Perceptron Questions</span>
                    <span className="text-indigo-600 font-bold">{perceptronCount}</span>
                  </label>
                  <input
                    type="range"
                    min="0"
                    max="6"
                    value={perceptronCount}
                    onChange={(e) => setPerceptronCount(parseInt(e.target.value))}
                    className="w-full"
                  />
                </div>

                <div>
                  <label className="flex items-center justify-between text-sm font-medium text-gray-700 mb-2">
                    <span>Value Iteration Questions</span>
                    <span className="text-indigo-600 font-bold">{valueIterationCount}</span>
                  </label>
                  <input
                    type="range"
                    min="0"
                    max="6"
                    value={valueIterationCount}
                    onChange={(e) => setValueIterationCount(parseInt(e.target.value))}
                    className="w-full"
                  />
                </div>

                <div className="pt-4 border-t border-gray-200">
                  <p className="text-lg font-semibold text-gray-800">
                    Total Questions: <span className="text-indigo-600">{getTotalQuestions()}</span>
                  </p>
                </div>
              </div>
            </div>

            <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Difficulty Level (for Nash & CSP)
              </label>
              <select
                value={difficulty}
                onChange={(e) => setDifficulty(e.target.value)}
                className="block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
              >
                <option value="easy">Easy</option>
                <option value="medium">Medium</option>
                <option value="hard">Hard</option>
              </select>
            </div>

            <div className="bg-white rounded-lg shadow-xl p-6 mb-6 text-center">
              <button
                onClick={generateMixedTest}
                disabled={loading || getTotalQuestions() === 0}
                className="bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white font-bold py-3 px-8 rounded-lg transition duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? 'Generating...' : `Generate Mixed Test (${getTotalQuestions()} questions)`}
              </button>
              {getTotalQuestions() === 0 && (
                <p className="text-red-600 text-sm mt-2">Please select at least one question</p>
              )}
            </div>
          </>
        )}

        {/* Error Message */}
        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-6">
            {error}
          </div>
        )}

        {/* Test Mode */}
        {testStarted && testQuestions.length > 0 && !testCompleted && (
          <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
            <div className="flex justify-between items-center mb-4">
              <div>
                <h2 className="text-2xl font-bold text-gray-800">
                  Question {currentQuestionIndex + 1} of {testQuestions.length}
                </h2>
                <p className="text-sm text-gray-600 mt-1">
                  Type: <span className="font-semibold text-indigo-600">
                    {getQuestionTypeLabel(testQuestions[currentQuestionIndex].questionType)}
                  </span>
                </p>
              </div>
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
            <div className="mb-6">
              <div className="w-full bg-gray-200 rounded-full h-2.5">
                <div
                  className="bg-gradient-to-r from-purple-600 to-pink-600 h-2.5 rounded-full transition-all"
                  style={{ width: `${((currentQuestionIndex + 1) / testQuestions.length) * 100}%` }}
                ></div>
              </div>
            </div>

            {/* Question Content */}
            {(() => {
              const currentQuestion = testQuestions[currentQuestionIndex];
                  return (
                    <>
                      {currentQuestion.questionType !== 'nash_equilibrium' && (
                        <div className="bg-gray-50 rounded-lg p-4 mb-4">
                          <p className="text-gray-700 whitespace-pre-wrap">{currentQuestion.text}</p>
                        </div>
                      )}

                      {renderQuestionContent(currentQuestion)}
                      
                      {currentQuestion.questionType === 'nash_equilibrium' && (
                        <div className="bg-gray-50 rounded-lg p-4 mb-4">
                          <h3 className="font-semibold text-gray-800 mb-2">Questions:</h3>
                          <ol className="list-decimal list-inside space-y-2 text-gray-700">
                            <li>Does this game have a pure strategy Nash Equilibrium?</li>
                            <li>If yes, identify all pure strategy Nash Equilibria.</li>
                            <li>Justify your answer using the definition of Nash Equilibrium.</li>
                          </ol>
                        </div>
                      )}

                      {renderAnswerInput(currentQuestion)}

                  <div className="flex gap-4 mt-6">
                    <button
                      onClick={handlePreviousQuestion}
                      disabled={currentQuestionIndex === 0}
                      className="bg-gray-500 hover:bg-gray-600 text-white font-bold py-2 px-6 rounded-lg transition duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      Previous
                    </button>
                    <button
                      onClick={handleNextQuestion}
                      disabled={loading || !canProceed(currentQuestion, testAnswers[currentQuestion.id])}
                      className="bg-green-600 hover:bg-green-700 text-white font-bold py-2 px-6 rounded-lg transition duration-200 disabled:opacity-50 disabled:cursor-not-allowed ml-auto"
                    >
                      {currentQuestionIndex === testQuestions.length - 1
                        ? 'Finish Test'
                        : 'Next Question'}
                    </button>
                  </div>
                </>
              );
            })()}
          </div>
        )}

        {/* Results */}
        {testCompleted && (
          <div className="bg-white rounded-lg shadow-xl p-6 mb-6">
            <h2 className="text-3xl font-bold text-gray-800 mb-6 text-center">
              Test Results
            </h2>

            <div className="bg-gradient-to-r from-purple-500 to-pink-600 rounded-lg p-6 mb-6 text-center text-white">
              <h3 className="text-xl font-semibold mb-2">Average Score</h3>
              <div className="text-5xl font-bold">
                {calculateAverageScore()}%
              </div>
            </div>

            <div className="space-y-4 mb-6">
              {testQuestions.map((q, idx) => {
                const evaluation = testEvaluations[q.id];
                const answer = testAnswers[q.id];
                const isCorrect = evaluation?.score >= 80 || evaluation?.is_correct === true;
                
                return (
                  <div key={q.id} className="border rounded-lg p-4">
                    <div className="flex justify-between items-center mb-2">
                      <div>
                        <h3 className="font-semibold text-gray-800">
                          Question {idx + 1}: {getQuestionTypeLabel(q.questionType)}
                        </h3>
                      </div>
                      <span className={`px-3 py-1 rounded-full text-sm font-bold ${
                        isCorrect
                          ? 'bg-green-100 text-green-800' 
                          : 'bg-red-100 text-red-800'
                      }`}>
                        {evaluation?.score !== undefined ? `${evaluation.score}%` : (isCorrect ? 'Correct' : 'Incorrect')}
                      </span>
                    </div>
                    {evaluation && (
                      <div className="mt-4">
                        <div className="bg-gray-50 rounded-lg p-3 mb-2">
                          <h4 className="font-semibold text-sm text-gray-700 mb-1">Your Answer:</h4>
                          <p className="text-sm text-gray-600">
                            {q.questionType === 'minmax_alpha_beta' 
                              ? `Root: ${answer?.root_value}, Leaves: ${answer?.visited_leaves}`
                              : answer}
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
              className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 text-white font-bold py-3 px-6 rounded-lg transition duration-200"
            >
              Start New Test
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export default MixedTestApp;

