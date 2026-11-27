import React from "react";


function CleanResult({ resultData }) {

  const handleDownload = () => {
  
    window.location.href = "http://127.0.0.1:8000/api/process-all";
    //BAKEND E BAK
  };

  // VERI YOKSA BU KISMI GOSTERME
  if (!resultData) return null;

  return (
    <div className="p-6 bg-gray-50 rounded-lg shadow-md mt-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-gray-800">
          Veri Temizleme Raporu
        </h2>
        <span className="bg-green-100 text-green-800 text-sm font-semibold px-3 py-1 rounded-full">
          İşlem Başarılı
        </span>
      </div>

      
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">

        <div className="bg-white p-4 rounded shadow border-l-4 border-blue-500">
          <p className="text-gray-500 text-sm">Toplam Kayıt</p>
          <p className="text-2xl font-bold">{resultData.file_info.total_merged_rows}</p>
        </div>

        <div className="bg-white p-4 rounded shadow border-l-4 border-red-500">
          <p className="text-gray-500 text-sm">Silinen Duplicate</p>
          <p className="text-2xl font-bold text-red-600">
            {resultData.file_info.removed_duplicates}
          </p>
        </div>

        <div className="bg-white p-4 rounded shadow border-l-4 border-green-500">
          <p className="text-gray-500 text-sm">Temizlenmiş Kayıt</p>
          <p className="text-2xl font-bold text-green-600">
            {resultData.file_info.cleaned_rows}
          </p>
        </div>

      </div>
  
      <div className="bg-white p-4 rounded shadow mb-6 text-sm text-gray-700">
        <p><strong>Null Oranı:</strong> %{resultData.profile.quality_metrics.null_percentage}</p>
        <p><strong>Duplicate Oranı:</strong> %{resultData.profile.quality_metrics.duplicate_percentage}</p>
      </div>
      <div className="flex justify-end">
        <button
          onClick={handleDownload}
          className="flex items-center bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 "
        >
          Temizlenmiş Veriyi İndir (CSV)
        </button>
      </div>
    </div>
  );
}

export default CleanResult;