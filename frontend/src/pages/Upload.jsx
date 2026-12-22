function Upload() {
  return (
    <div className="page">
      <h1>Welcome to BillSaathi</h1>
      <p>Understand your hospital bill with confidence.</p>

      <div className="upload-box">
        <h3>Upload Hospital Bill</h3>
        <input type="file" accept=".pdf,.jpg,.jpeg,.png" />
        <p>Supported formats: PDF, JPG, PNG</p>
        <button>Upload Bill</button>
      </div>
    </div>
  );
}

export default Upload;