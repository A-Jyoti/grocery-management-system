import React, { useCallback, useState, useRef } from 'react';
import { Upload, Loader2, Camera, X } from 'lucide-react';
import api from '../api';

const ImageUpload = ({ onUploadSuccess }) => {
    const [isDragging, setIsDragging] = useState(false);
    const [uploading, setUploading] = useState(false);
    const [isCameraOpen, setIsCameraOpen] = useState(false);
    const videoRef = useRef(null);
    const canvasRef = useRef(null);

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
            checkMissingFields(response.data);
        } catch (error) {
            console.error("Upload failed", error);
            alert("Failed to upload image.");
        } finally {
            setUploading(false);
            if (isCameraOpen) closeCamera();
        }
    };

    const checkMissingFields = (data) => {
        if (data.missing_fields && data.missing_fields.length > 0) {
            alert(`⚠️ Warning: The following details were not detected: ${data.missing_fields.join(', ')}. Please check the packet.`);
        }
    };

    const openCamera = async () => {
        setIsCameraOpen(true);
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
            if (videoRef.current) {
                videoRef.current.srcObject = stream;
            }
        } catch (err) {
            console.error("Error accessing camera:", err);
            alert("Could not access camera. Please ensure you have given permission.");
            setIsCameraOpen(false);
        }
    };

    const closeCamera = () => {
        if (videoRef.current && videoRef.current.srcObject) {
            const tracks = videoRef.current.srcObject.getTracks();
            tracks.forEach(track => track.stop());
        }
        setIsCameraOpen(false);
    };

    const captureImage = () => {
        if (!videoRef.current || !canvasRef.current) return;

        const video = videoRef.current;
        const canvas = canvasRef.current;

        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;

        const context = canvas.getContext('2d');
        context.drawImage(video, 0, 0, canvas.width, canvas.height);

        canvas.toBlob((blob) => {
            if (blob) {
                const file = new File([blob], "captured_image.jpg", { type: "image/jpeg" });
                processFile(file);
            }
        }, 'image/jpeg');
    };

    if (isCameraOpen) {
        return (
            <div className="mt-6 p-4 border-2 border-slate-300 rounded-xl bg-black relative overflow-hidden flex flex-col items-center justify-center">
                <video
                    ref={videoRef}
                    autoPlay
                    playsInline
                    className="w-full h-64 object-cover rounded-lg mb-4"
                />
                <canvas ref={canvasRef} className="hidden" />

                <div className="flex space-x-4">
                    <button
                        onClick={closeCamera}
                        className="p-2 bg-white/20 text-white rounded-full hover:bg-white/30 transition shadow-lg backdrop-blur-sm"
                    >
                        <X className="w-6 h-6" />
                    </button>
                    <button
                        onClick={captureImage}
                        disabled={uploading}
                        className="px-6 py-2 bg-green-500 hover:bg-green-600 text-white font-semibold rounded-full shadow-lg flex items-center space-x-2 transition"
                    >
                        {uploading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Camera className="w-5 h-5" />}
                        <span>{uploading ? 'Processing...' : 'Capture'}</span>
                    </button>
                </div>
            </div>
        );
    }

    return (
        <div
            className={`
                mt-6 p-8 border-2 border-dashed rounded-xl transition-all duration-300 text-center cursor-pointer relative
                ${isDragging ? 'border-green-500 bg-green-50' : 'border-slate-300 bg-white hover:border-slate-400'}
            `}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            onClick={(e) => {
                // Prevent opening file dialog if clicking buttons inside (if any)
                if (e.target.closest('button')) return;
                document.getElementById('fileInput').click();
            }}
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
                        <p className="text-sm text-slate-500 mb-2">or click to browse</p>

                        <div className="flex items-center w-full justify-center mt-2">
                            <div className="h-px bg-slate-200 w-1/3"></div>
                            <span className="text-xs text-slate-400 uppercase mx-2 px-1">or</span>
                            <div className="h-px bg-slate-200 w-1/3"></div>
                        </div>

                        <button
                            type="button"
                            onClick={(e) => {
                                e.stopPropagation();
                                openCamera();
                            }}
                            className="mt-2 px-4 py-2 bg-indigo-50 border border-indigo-100 text-indigo-600 hover:bg-indigo-100 rounded-lg text-sm font-medium flex items-center space-x-2 transition"
                        >
                            <Camera className="w-4 h-4" />
                            <span>Open Camera</span>
                        </button>
                    </>
                )}
            </div>
        </div>
    );
};

export default ImageUpload;
