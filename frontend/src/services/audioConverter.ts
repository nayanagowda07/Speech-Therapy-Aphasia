/**
 * Audio conversion utilities for frontend
 * Converts WebM/Opus audio to WAV format
 */

export async function convertWebMToWAV(webmBlob: Blob): Promise<Blob> {
  try {
    console.log('🔄 Converting WebM to WAV...');
    console.log('📦 Input blob size:', webmBlob.size, 'bytes');
    console.log('📋 Input type:', webmBlob.type);
    
    // Create audio context
    const audioContext = new (window.AudioContext || (window as any).webkitAudioContext)();
    
    // Decode the WebM audio
    const arrayBuffer = await webmBlob.arrayBuffer();
    console.log('📊 ArrayBuffer size:', arrayBuffer.byteLength);
    
    const audioBuffer = await audioContext.decodeAudioData(arrayBuffer);
    
    console.log('✅ Audio decoded');
    console.log('📊 Sample rate:', audioBuffer.sampleRate);
    console.log('📊 Channels:', audioBuffer.numberOfChannels);
    console.log('📊 Duration:', audioBuffer.duration, 'seconds');
    console.log('📊 Length:', audioBuffer.length, 'samples');
    
    // Convert to WAV
    const wavBlob = audioBufferToWav(audioBuffer);
    
    console.log('✅ Converted to WAV');
    console.log('📦 Output blob size:', wavBlob.size, 'bytes');
    console.log('📋 Output type:', wavBlob.type);
    
    // Verify WAV header
    const wavView = new Uint8Array(await wavBlob.arrayBuffer());
    const header = String.fromCharCode(wavView[0], wavView[1], wavView[2], wavView[3]);
    console.log('📋 WAV header:', header, '(should be RIFF)');
    
    return wavBlob;
  } catch (error) {
    console.error('❌ WebM to WAV conversion failed:', error);
    console.error('Error details:', error instanceof Error ? error.message : String(error));
    throw error;
  }
}

function audioBufferToWav(audioBuffer: AudioBuffer): Blob {
  const numberOfChannels = audioBuffer.numberOfChannels;
  const sampleRate = audioBuffer.sampleRate;
  const format = 1; // PCM
  const bitDepth = 16;
  
  const bytesPerSample = bitDepth / 8;
  const blockAlign = numberOfChannels * bytesPerSample;
  
  // Get audio data
  const channels: Float32Array[] = [];
  for (let i = 0; i < numberOfChannels; i++) {
    channels.push(audioBuffer.getChannelData(i));
  }
  
  // Interleave channels and convert to PCM
  const length = audioBuffer.length * numberOfChannels * bytesPerSample;
  const arrayBuffer = new ArrayBuffer(44 + length);
  const view = new DataView(arrayBuffer);
  
  // WAV header
  const writeString = (offset: number, string: string) => {
    for (let i = 0; i < string.length; i++) {
      view.setUint8(offset + i, string.charCodeAt(i));
    }
  };
  
  writeString(0, 'RIFF');
  view.setUint32(4, 36 + length, true);
  writeString(8, 'WAVE');
  writeString(12, 'fmt ');
  view.setUint32(16, 16, true); // Subchunk1Size
  view.setUint16(20, format, true); // AudioFormat
  view.setUint16(22, numberOfChannels, true); // NumChannels
  view.setUint32(24, sampleRate, true); // SampleRate
  view.setUint32(28, sampleRate * blockAlign, true); // ByteRate
  view.setUint16(32, blockAlign, true); // BlockAlign
  view.setUint16(34, bitDepth, true); // BitsPerSample
  writeString(36, 'data');
  view.setUint32(40, length, true); // Subchunk2Size
  
  // Write audio data
  let offset = 44;
  const volume = 0.8;
  
  for (let i = 0; i < audioBuffer.length; i++) {
    for (let channel = 0; channel < numberOfChannels; channel++) {
      let sample = channels[channel][i] * volume;
      
      // Clamp sample
      sample = Math.max(-1, Math.min(1, sample));
      
      // Convert to 16-bit PCM
      sample = sample < 0 ? sample * 0x8000 : sample * 0x7FFF;
      
      view.setInt16(offset, sample, true);
      offset += 2;
    }
  }
  
  return new Blob([arrayBuffer], { type: 'audio/wav' });
}

export async function ensureWavFormat(blob: Blob): Promise<Blob> {
  // If already WAV, return as is
  if (blob.type === 'audio/wav' || blob.type === 'audio/x-wav') {
    console.log('✅ Already WAV format');
    return blob;
  }
  
  // If WebM or Opus, convert to WAV
  if (blob.type.includes('webm') || blob.type.includes('opus')) {
    console.log('🔄 WebM/Opus detected, converting to WAV...');
    return convertWebMToWAV(blob);
  }
  
  // For other formats, try conversion
  console.log('⚠️ Unknown format:', blob.type, 'attempting conversion...');
  return convertWebMToWAV(blob);
}
