
import { useState } from "react";
import "./App.css";
import axios from "axios";
import SplineBackground from "./SplineBackground";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

function App() {
  const [url, setUrl] = useState("");
  // const [alias, setAlias] = useState("");
  const [result, setResult] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);


  const copyToClipboard = async () => {
    if (!result) return;
    await navigator.clipboard.writeText(result);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  // ✅ URL VALIDATION FUNCTION
  const isValidUrl = (string: string) => {
    try {
      new URL(string);
      return true;
    } catch (_) {
      return false;
    }
  };


  const shorten = async () => {
    setError("");
    setResult("");
    setLoading(true);

    if (!isValidUrl(url)) {
      setError("Please enter a valid URL (e.g., https://example.com)");
      setLoading(false);
      return;
    }

    if (!url) {
      setError("Please Enter valid URL to shorten.");
      setLoading(false);
    } else {

      try {
        const res = await api.post("/api/shorten", {
          original_url: url,
        });

        setResult(res.data.short_url);
      } catch (err: any) {
        if (err.response?.status === 429) {
          setError("Rate limit exceeded. Try again later.");
        } else {
          setError(err.response?.data?.detail || "Something went wrong");
        }
      } finally {
        setLoading(false);
      }
    }
  };

  // return (
  //   <div className="container">
  //     <div className="card">
  //       <h1>URL Shortener</h1>

  //       <input
  //         placeholder="Enter long URL"
  //         value={url}
  //         onChange={(e) => setUrl(e.target.value)}
  //       />

  //       {/* <input
  //         placeholder="Custom alias (optional)"
  //         value={alias}
  //         onChange={(e) => setAlias(e.target.value)}
  //       /> */}

  //       <button onClick={shorten} disabled={loading}>
  //         {loading ? "Shortening..." : "Shorten"}
  //       </button>

  //       {result && (
  //         <div className="result">
  //           <p>Short URL</p>

  //           <div style={{ display: "flex", gap: "8px", justifyContent: "center" }}>
  //             <a href={result} target="_blank" rel="noreferrer">
  //               {result}
  //             </a>

  //             <button
  //               onClick={copyToClipboard}
  //               style={{
  //                 padding: "6px 10px",
  //                 fontSize: "13px",
  //                 background: "#16a34a",
  //               }}
  //             >
  //               {copied ? "Copied!" : "Copy"}
  //             </button>
  //           </div>
  //           <footer className="footer">
  //             © {new Date().getFullYear()} URL Shortener · Made with 💗 not coffee ☕
  //           </footer>
  //         </div>
  //       )}


  //       {error && <div className="error">{error}</div>}
  //     </div>
  //   </div>
  // );
  return (
    <>
      <SplineBackground />

      <div className="container">
        <div className="card">
          <h1>URL Shortener</h1>
          <p id="container_paragraph">Expires in 365 days</p>
          <input
            placeholder="Enter long URL"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
          />

          <button onClick={shorten} disabled={loading}>
            {loading ? "Shortening..." : "Shorten"}
          </button>

          {result && (
            <div className="result">
              <p>Short URL</p>

              <div className="result-actions" style={{ display: "flex", gap: "8px", justifyContent: "center" }}>
                <a href={result} target="_blank" rel="noreferrer">
                  {result}
                </a>

                <button
                  onClick={copyToClipboard}
                  style={{
                    padding: "6px 10px",
                    fontSize: "13px",
                    background: "#22c55e",
                  }}
                >
                  {copied ? "Copied!" : "Copy"}
                </button>
              </div>
            </div>
          )}

          {error && <div className="error">{error}</div>}
        </div>

        <footer className="footer">
          {new Date().getFullYear()} URL Shortener · Built by <a href="https://www.linkedin.com/in/saikumar-mujja/" target="_blank">Saikumar Mujja</a> with 💗 not Coffee ☕
        </footer>
      </div>
    </>
  );

}

export default App;
