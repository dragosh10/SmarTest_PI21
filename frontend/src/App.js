import NashEquilibriumApp from "./NashEquilibriumApp";
import MinMaxAlphaBetaApp from "./MinMaxAlphaBetaApp";
import BacktrackingCSPApp from "./BacktrackingCSPApp";
import ProblemStrategySelectionApp from "./ProblemStrategySelectionApp";
import QLearningApp from "./QLearningApp";
import PerceptronApp from "./PerceptronApp";
import ValueIterationApp from "./ValueIterationApp";
import MixedTestApp from "./MixedTestApp";
import { useState } from "react";

function App() {
    const [mode, setMode] = useState("nash");

    return (
        <div>
            <div style={{ 
                padding: "20px", 
                textAlign: "center", 
                backgroundColor: "#f3f4f6",
                borderBottom: "2px solid #e5e7eb"
            }}>
                <div style={{ maxWidth: "1200px", margin: "0 auto", display: "flex", gap: "10px", justifyContent: "center", flexWrap: "wrap" }}>
                    <button 
                        onClick={() => setMode("nash")}
                        style={{
                            padding: "10px 20px",
                            backgroundColor: mode === "nash" ? "#4f46e5" : "#ffffff",
                            color: mode === "nash" ? "#ffffff" : "#374151",
                            border: "2px solid #4f46e5",
                            borderRadius: "8px",
                            fontWeight: "600",
                            cursor: "pointer",
                            transition: "all 0.2s"
                        }}
                    >
                        Nash Equilibrium
                    </button>
                    <button 
                        onClick={() => setMode("minmax")}
                        style={{
                            padding: "10px 20px",
                            backgroundColor: mode === "minmax" ? "#4f46e5" : "#ffffff",
                            color: mode === "minmax" ? "#ffffff" : "#374151",
                            border: "2px solid #4f46e5",
                            borderRadius: "8px",
                            fontWeight: "600",
                            cursor: "pointer",
                            transition: "all 0.2s"
                        }}
                    >
                        MinMax + Alpha-Beta
                    </button>
                    <button 
                        onClick={() => setMode("csp")}
                        style={{
                            padding: "10px 20px",
                            backgroundColor: mode === "csp" ? "#4f46e5" : "#ffffff",
                            color: mode === "csp" ? "#ffffff" : "#374151",
                            border: "2px solid #4f46e5",
                            borderRadius: "8px",
                            fontWeight: "600",
                            cursor: "pointer",
                            transition: "all 0.2s"
                        }}
                    >
                        Backtracking CSP
                    </button>
                    <button 
                        onClick={() => setMode("strategy")}
                        style={{
                            padding: "10px 20px",
                            backgroundColor: mode === "strategy" ? "#4f46e5" : "#ffffff",
                            color: mode === "strategy" ? "#ffffff" : "#374151",
                            border: "2px solid #4f46e5",
                            borderRadius: "8px",
                            fontWeight: "600",
                            cursor: "pointer",
                            transition: "all 0.2s"
                        }}
                    >
                        Problem Strategy Selection
                    </button>
                    <button 
                        onClick={() => setMode("qlearning")}
                        style={{
                            padding: "10px 20px",
                            backgroundColor: mode === "qlearning" ? "#4f46e5" : "#ffffff",
                            color: mode === "qlearning" ? "#ffffff" : "#374151",
                            border: "2px solid #4f46e5",
                            borderRadius: "8px",
                            fontWeight: "600",
                            cursor: "pointer",
                            transition: "all 0.2s"
                        }}
                    >
                        Q-Learning
                    </button>
                    <button 
                        onClick={() => setMode("perceptron")}
                        style={{
                            padding: "10px 20px",
                            backgroundColor: mode === "perceptron" ? "#4f46e5" : "#ffffff",
                            color: mode === "perceptron" ? "#ffffff" : "#374151",
                            border: "2px solid #4f46e5",
                            borderRadius: "8px",
                            fontWeight: "600",
                            cursor: "pointer",
                            transition: "all 0.2s"
                        }}
                    >
                        Perceptron
                    </button>
                    <button 
                        onClick={() => setMode("valueiteration")}
                        style={{
                            padding: "10px 20px",
                            backgroundColor: mode === "valueiteration" ? "#4f46e5" : "#ffffff",
                            color: mode === "valueiteration" ? "#ffffff" : "#374151",
                            border: "2px solid #4f46e5",
                            borderRadius: "8px",
                            fontWeight: "600",
                            cursor: "pointer",
                            transition: "all 0.2s"
                        }}
                    >
                        Value Iteration
                    </button>
                    <button 
                        onClick={() => setMode("mixed")}
                        style={{
                            padding: "10px 20px",
                            backgroundColor: mode === "mixed" ? "#9333ea" : "#ffffff",
                            color: mode === "mixed" ? "#ffffff" : "#374151",
                            border: "2px solid #9333ea",
                            borderRadius: "8px",
                            fontWeight: "600",
                            cursor: "pointer",
                            transition: "all 0.2s"
                        }}
                    >
                        🔀 Mixed Test
                    </button>
                </div>
            </div>

            {mode === "nash" ? <NashEquilibriumApp /> : 
             mode === "minmax" ? <MinMaxAlphaBetaApp /> : 
             mode === "csp" ? <BacktrackingCSPApp /> :
             mode === "strategy" ? <ProblemStrategySelectionApp /> :
             mode === "qlearning" ? <QLearningApp /> :
             mode === "perceptron" ? <PerceptronApp /> :
             mode === "valueiteration" ? <ValueIterationApp /> :
             <MixedTestApp />}
        </div>
    );
}

export default App;
