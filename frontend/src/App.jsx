import { useState } from 'react';
import axios from 'axios';
import './App.css';

const API_URL = 'http://localhost:8000';

function App() {
  const [gameState, setGameState] = useState('start'); 
  const [questions, setQuestions] = useState([]);
  const [userAnswers, setUserAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');

  const startQuiz = async () => {
    try {
      const res = await axios.get(`${API_URL}/questions`);
      setQuestions(res.data);

      const initialAnswers = {};
      res.data.forEach(q => initialAnswers[q.id] = '');
      setUserAnswers(initialAnswers);

      setGameState('playing');
      setError('');
    } catch {
      setError('Lỗi tải câu hỏi, vui lòng thử lại!');
    }
  };

  const handleSelectAnswer = (questionId, answer) => {
    setUserAnswers(prev => ({ ...prev, [questionId]: answer }));
  };

  const submitQuiz = async () => {
    const allAnswered = Object.values(userAnswers).every(ans => ans !== '');
    if (!allAnswered) {
      setError('Vui lòng trả lời tất cả các câu hỏi!');
      return;
    }

    const payload = {
      answers: Object.entries(userAnswers).map(([qId, selected]) => ({
        question_id: Number(qId),
        selected_answer: selected
      }))
    };

    try {
      const res = await axios.post(`${API_URL}/submit`, payload);
      setResult(res.data);
      setGameState('result');
      setError('');
    } catch {
      setError('Lỗi nộp bài, vui lòng thử lại!');
    }
  };

  const resetQuiz = () => {
    setGameState('start');
    setResult(null);
    setUserAnswers({});
  };

  return (
    <div className="app-container">
      <h1>Ứng dụng trắc nghiệm</h1>

      {gameState === 'start' && (
        <div className="start-screen">
          <p>Bạn sẽ làm 12 câu hỏi trắc nghiệm.</p>
          <button className="primary-btn" onClick={startQuiz}>
            Bắt đầu làm bài
          </button>
          {error && <p className="error">{error}</p>}
        </div>
      )}

      {gameState === 'playing' && (
        <div className="quiz-screen">
          {questions.map((q, index) => (
            <div key={q.id} className="question-card">
              <h3>Câu {index + 1}: {q.question}</h3>

              {/* Multiple choice */}
              {q.type === 'multiple' && (
                <div className="options-list">
                  {q.options.map(option => (
                    <label
                      key={option}
                      className={`option-item ${userAnswers[q.id] === option ? 'selected' : ''}`}
                    >
                      <input
                        type="radio"
                        name={`question-${q.id}`}
                        value={option}
                        checked={userAnswers[q.id] === option}
                        onChange={() => handleSelectAnswer(q.id, option)}
                      />
                      {option}
                    </label>
                  ))}
                </div>
              )}

              {/* Text question */}
              {q.type === 'text' && (
                <input
                  type="text"
                  placeholder="Nhập câu trả lời..."
                  value={userAnswers[q.id] || ''}
                  onChange={(e) => handleSelectAnswer(q.id, e.target.value)}
                  style={{
                    marginTop: '10px',
                    padding: '10px',
                    width: '100%',
                    borderRadius: '8px',
                    border: '1px solid #ccc'
                  }}
                />
              )}
            </div>
          ))}

          {error && <p className="error">{error}</p>}

          <button className="primary-btn submit-btn" onClick={submitQuiz}>
            Nộp bài
          </button>
        </div>
      )}

      {gameState === 'result' && result && (
        <div className="result-screen">
          <div className="score-summary">
            <h2>Kết quả bài làm</h2>
            <p>
              Số câu đúng: <span>{result.correct_count}/{result.total_questions}</span>
            </p>
            <p>
              Tổng điểm: <span className="score">{result.total_score}/10</span>
            </p>
          </div>

          <div className="result-details">
            <h3>Chi tiết:</h3>
            {result.details.map((item, index) => (
  <div
    key={index}
    className={`detail-card ${item.is_correct ? 'correct' : 'wrong'}`}
  >
    <p><strong>Câu {index + 1}: {item.question}</strong></p>
    <p>Đáp án của bạn: {item.selected_answer}</p>
    {!item.is_correct && (
      <p>Đáp án đúng: {item.correct_answer}</p>
    )}
  </div>
))}
          </div>

          <button className="primary-btn" onClick={resetQuiz}>
            Làm lại bài
          </button>
        </div>
      )}
    </div>
  );
}

export default App;