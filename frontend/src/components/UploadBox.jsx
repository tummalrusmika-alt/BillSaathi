function UploadBox({ onFileSelect }) {
  return (
    <div className="upload-box">
      <h2>Upload Hospital Bill</h2>
      <p>Select your hospital bill in PDF or image format.</p>

      <input
        type="file"
        accept=".pdf,.jpg,.jpeg,.png"
        onChange={(e) => onFileSelect(e.target.files[0])}
      />
    </div>
  );
}

export default UploadBox;