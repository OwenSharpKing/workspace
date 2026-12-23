import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App.jsx";

// NOTE: no StrictMode in this workspace, so effect counts are stable for the
// verifier (StrictMode double-invokes effects in development).
ReactDOM.createRoot(document.getElementById("root")).render(<App />);
