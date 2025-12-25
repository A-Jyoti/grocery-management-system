import React, { useCallback, useState } from 'react';
import { Upload, Loader2 } from 'lucide-react';
import api from '../api';

const ImageUpload = ({ onUploadSuccess }) => {
    const [isDragging, setIsDragging] = useState(false);
    const [uploading, setUploading] = useState(false);

    const handleDragOver = useCallback((e) => {
        e.preventDefault();
        setIsDragging(true);
    }, []);

    const handleDragLeave = useCallback((e) => {
        e.preventDefault();
        setIsDragging(false);
    }, []);

    const handleDrop = useCallback(async (e) => {
        e.preventDefault();
        setIsDragging(false);
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            await processFile(files[0]);
        }
    }, []);

    const handleFileInput = async (e) => {
        const files = e.target.files;
        if (files.length > 0) {
            await processFile(files[0]);
        }
    };

    const processFile = async (file) => {
        setUploading(true);
        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await api.post('/upload', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            });
            onUploadSuccess(response.data);
        } catch (error) {
            console.error("Upload failed", error);
            alert("Failed to upload image.");
        } finally {
            setUploading(false);
        }
    };

    return (
        <div
            className={`
                mt-6 p-8 border-2 border-dashed rounded-xl transition-all duration-300 text-center cursor-pointer
                ${isDragging ? 'border-green-500 bg-green-50' : 'border-slate-300 bg-white hover:border-slate-400'}
            `}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            onClick={() => document.getElementById('fileInput').click()}
        >
            <input
                id="fileInput"
                type="file"
                className="hidden"
                accept="image/*"
                onChange={handleFileInput}
            />

            <div className="flex flex-col items-center justify-center space-y-3">
                {uploading ? (
                    <>
                        <Loader2 className="h-10 w-10 text-green-600 animate-spin" />
                        <p className="text-slate-600 font-medium">Analyzing with Gemini...</p>
                    </>
                ) : (
                    <>
                        <div className="p-3 bg-green-100 rounded-full">
                            <Upload className="h-8 w-8 text-green-600" />
                        </div>
                        <p className="text-lg font-semibold text-slate-700">Drop grocery packet here</p>
                        <p className="text-sm text-slate-500">or click to browse</p>
                    </>
                )}
            </div>
        </div>
    );
};

export default ImageUpload;
