import React, { useState } from "react";
import axios from "axios";
import Dashboard from "./DataSummary";

function DataPlatform() {
    const [selectedFile, setSelectedFile] = useState(null);
    const [memoryCount, setMemoryCount] = useState(0); // Backend'de bekleyen dosya sayısı
    const [isLoading, setIsLoading] = useState(false);
    const [resultData, setResultData] = useState(null);

    
    const handleFileChange = (e) => {
        setSelectedFile(e.target.files[0]);
    };


    const handleUploadToMemory = async () => {
        if (!selectedFile) {
            alert("Lütfen önce bir dosya seçin!");
            return;
        }

        const formData = new FormData();
        formData.append("file", selectedFile);

        setIsLoading(true);
        try {
           
            const response = await axios.post("http://localhost:8000/api/upload", formData);

            if (response.data.success) {
                setMemoryCount(response.data.current_memory_count);
                alert(`${selectedFile.name} hafızaya eklendi! Sıradaki dosyayı seçebilirsiniz.`);
                setSelectedFile(null); // Input'u temizle
                // Dosya input alanını sıfırladım tekrar tekrar dosya seçmesini göstermek için siz upload/files kullanabilirsiniz bende çalışmadı:
                document.getElementById("fileInput").value = "";
            }
        } catch (error) {
            console.error("Upload Error:", error);
            alert("Dosya yüklenirken hata oluştu!");
        } finally {
            setIsLoading(false);
        }
    };

    //  Hafızadakileri Birleştirme ve Temizleme kısmı eğer listeye atama yaptıysanız bu kısım aynı kalabilir
    const handleProcessAll = async () => {
        if (memoryCount === 0) {
            alert("Hafızada işlenecek dosya yok. Önce dosya ekleyin!");
            return;
        }

        setIsLoading(true);
        try {
            const response = await axios.post("http://localhost:8000/api/process-all");

            if (response.data.success) {
                setResultData(response.data); // Gelen istatistikleri state'e kaydet
                setMemoryCount(0); // İşlem bitince hafızayı sıfırladım veriyi tekrarlamamak veya güvenlik açısından diye düşünebilirsiniz
            }
        } catch (error) {
            console.error("Process Error:", error);
            alert("İşlem sırasında hata oluştu!");
        } finally {
            setIsLoading(false);
        }
    };


    return (
        <div className="min-h-screen bg-gray-100 p-8">
            <div className="max-w-4xl mx-auto space-y-6">

                <div className="bg-white p-6 rounded-xl shadow-md">
                    <h1 className="text-3xl font-bold text-gray-800  my-6">AI Data Quality Platform</h1>

                    <div className="flex items-center space-x-4">
                        <input
                            id="fileInput"
                            type="file"
                            accept=".csv"
                            onChange={handleFileChange}
                            className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
                        />
                        <button
                            onClick={handleUploadToMemory}
                            disabled={isLoading || !selectedFile}
                            className="bg-blue-600 text-white px-6 py-2 rounded-full font-semibold hover:bg-blue-700 disabled:bg-gray-400 transition"
                        >
                            {isLoading ? "Ekleniyor..." : "Hafızaya Ekle"}
                        </button>
                    </div>

                    <div className="mt-8 p-4 bg-blue-50 rounded-lg flex items-center justify-between border border-blue-100">
                        <div>
                            <p className="text-blue-800 font-medium">Bekleyen Dosyalar</p>
                            <p className="text-2xl font-bold text-blue-600">{memoryCount} Adet CSV</p>
                        </div>

                        <button
                            onClick={handleProcessAll}
                            disabled={isLoading || memoryCount === 0}
                            className="bg-green-500 text-white px-6 py-3 rounded-lg font-bold hover:bg-green-600 disabled:bg-gray-300 transition shadow"
                        >
                            {isLoading ? "İşleniyor..." : "Verileri Birleştir & Temizle"}
                        </button>
                    </div>
                    <div>
                        {resultData && (
                            <Dashboard resultData={resultData} /> 
                             )}
                    </div>
                             
                </div>
                    

            </div>
              
        </div>
        
    );
}

export default DataPlatform;