$ErrorActionPreference = 'Stop'
Write-Host '=== DocuMind RAG / Task 4 / Gemini verification ===' -ForegroundColor Cyan
Write-Host '1. Backend dependency installation'
python -m pip install -r backend/requirements.txt
Write-Host '2. Backend tests (expected: 6 passed)'
python -m pytest -q backend/tests
Write-Host '3. Python compile check'
python -m compileall -q backend/app backend/tests
Write-Host '4. Configure Gemini in backend/.env'
Write-Host '   GEMINI_API_KEY=your_key_here'
Write-Host '   GEMINI_MODEL=gemini-2.5-flash'
Write-Host '5. Docker build + start'
docker compose up --build -d
Write-Host '6. Health check'
Invoke-RestMethod http://localhost:8000/health | ConvertTo-Json
Write-Host '7. Open http://localhost:5173 and upload data/sample_docs/rag_demo.md'
Write-Host '8. Ask: What is the RAG pipeline?'
Write-Host '9. Confirm answer is grounded and sources are returned.'
Write-Host '10. Ask a question not answered by the document and confirm the assistant refuses to invent information.'
Write-Host '=== Verification complete ===' -ForegroundColor Green
