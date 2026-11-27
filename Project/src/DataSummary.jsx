import React from "react";
import ChatComment from "./ChatAnswer";
import ChatBox from "./Chatbox";
function Dashboard({ resultData }) {
  
  if (!resultData) return null;

  const handleDownload = () => {
    window.location.href = "http://localhost:8000/api/download-cleaned";
  };

  return (
  <div className="animate-fade-in-up mt-8">
      
   
      <div className="bg-white p-6 rounded-xl shadow-md border-t-4 border-green-500 mb-6">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold text-gray-800">Analiz Ve Temizlik Raporu</h2>
          <span className="bg-green-100 text-green-800 px-3 py-1 rounded-full text-sm font-bold">
            İşlem Başarılı
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="bg-gray-50 p-4 rounded-lg border border-gray-200">
            <p className="text-gray-500 text-sm font-medium">Toplam İşlenen Satır</p>
            <p className="text-3xl font-bold text-gray-800">{resultData.file_info?.total_merged_rows}</p>
          </div>

          <div className="bg-red-50 p-4 rounded-lg border border-red-100">
            <p className="text-red-500 text-sm font-medium">Silinen Duplicate</p>
            <p className="text-3xl font-bold text-red-600">{resultData.file_info?.removed_duplicates}</p>
          </div>

          <div className="bg-green-50 p-4 rounded-lg border border-green-100">
            <p className="text-green-600 text-sm font-medium">Temiz Kalan Kayıt</p>
            <p className="text-3xl font-bold text-green-600">{resultData.file_info?.cleaned_rows}</p>
          </div>
        </div>

        <div className="flex justify-end">
          <button
            onClick={handleDownload}
            className="bg-gray-800 text-white px-8 py-3 rounded-lg font-bold hover:bg-black transition shadow-lg flex items-center"
          >
            Temizlenmiş Dosyayı İndir
          </button>
        </div>
      </div>

     
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
    
        <div className="lg:col-span-2">

          <div className="bg-gray-800 text-white px-5 py-4 shadow-lg rounded-xl">
             <ChatComment resultData={resultData} />
          </div>
        </div>

        
        <div className="lg:col-span-1">
          <div className="sticky top-6 mb-5">
            
            <ChatBox resultData={resultData} />
          </div>
        </div>

      </div>

    </div>
  );
}

export default Dashboard;
