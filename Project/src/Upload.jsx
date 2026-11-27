import React, { useState } from "react";
import axios from "axios";

function Upload() {
  const [selectedFiles, setSelectedFiles] = useState([]);

  const handleFileChange = (e) => {
    setSelectedFiles(Array.from(e.target.files));
  };

  const handleUpload = async () => {
    if (selectedFiles.length === 0) {
      alert("Lütfen önce en az bir dosya seçin!");
      return;
    }

    const formData = new FormData();

    // DOSYALARI TEK TEK EKLE
    selectedFiles.forEach((file) => {
      formData.append("files", file); 
    });

    try {
      const response = await axios.post(
        "http://localhost:8000/upload",
        formData
      );

      console.log("Yükleme Başarılı:", response.data);
      alert(`${response.data.added_files.length} dosya başarıyla eklendi!`);
      setSelectedFiles([]); // Formu temizle
    } catch (error) {
      console.error("Upload Error:", error.response?.data || error.message);
      alert(error.response?.data?.detail || "Dosya yüklenirken bir hata oluştu.");
    }
  };

  return (
    <div className="p-4">
      <h1 className="text-2xl font-bold mb-4">Veri Yükleme</h1>

      <input
        type="file"
        accept=".csv"
        multiple
        onChange={handleFileChange}
        className="block mb-4"
      />

      {selectedFiles.length > 0 && (
        <div className="mb-4 text-sm text-gray-600">
          <strong>Seçilen Dosyalar:</strong>
          <ul>
            {selectedFiles.map((file, idx) => (
              <li key={idx}>{file.name} Eklendi</li>
            ))}
          </ul>
        </div>
      )}

      <button
        onClick={handleUpload}
        className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600"
      >
        Yüklemeyi Başlat
      </button>
    </div>
  );
}
export default Upload;
