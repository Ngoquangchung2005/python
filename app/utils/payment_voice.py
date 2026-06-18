from __future__ import annotations

import asyncio
import logging
import os
import subprocess
import sys
import tempfile
import threading
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


def payment_received_message(amount: Any) -> str:
    return f"Thanh toán thành công {_format_vnd_for_speech(amount)}"


def speak_payment_received(amount: Any) -> bool:
    if os.getenv("SUPERPOS_DISABLE_PAYMENT_VOICE", "").strip() == "1":
        return False

    message = payment_received_message(amount)
    if _tts_provider() in {"edge", "edge_tts", "microsoft"}:
        if _speak_with_edge_tts(message):
            return True

    if _tts_provider() in {"google", "google_cloud", "gcp"}:
        if _speak_with_google_tts(message):
            return True

    return _speak_with_windows_sapi(message)


def speak_payment_received_async(amount: Any) -> None:
    thread = threading.Thread(
        target=speak_payment_received,
        args=(amount,),
        name="SuperPOSPaymentVoice",
        daemon=True,
    )
    thread.start()


def _tts_provider() -> str:
    return os.getenv("SUPERPOS_TTS_PROVIDER", "windows").strip().lower()


def _speak_with_edge_tts(message: str) -> bool:
    try:
        import edge_tts
    except ImportError:
        return False

    voice = os.getenv("SUPERPOS_EDGE_TTS_VOICE", "vi-VN-HoaiMyNeural").strip() or "vi-VN-HoaiMyNeural"
    rate = os.getenv("SUPERPOS_EDGE_TTS_RATE", "+0%").strip() or "+0%"
    volume = os.getenv("SUPERPOS_EDGE_TTS_VOLUME", "+0%").strip() or "+0%"
    pitch = os.getenv("SUPERPOS_EDGE_TTS_PITCH", "+0Hz").strip() or "+0Hz"

    try:
        fd, audio_path = tempfile.mkstemp(prefix="superpos-payment-edge-", suffix=".mp3")
        os.close(fd)
        asyncio.run(
            edge_tts.Communicate(
                text=message,
                voice=voice,
                rate=rate,
                volume=volume,
                pitch=pitch,
            ).save(audio_path)
        )
    except (OSError, RuntimeError, asyncio.CancelledError) as exc:
        logger.debug("Edge TTS không tạo được audio: %s", exc)
        try:
            Path(audio_path).unlink(missing_ok=True)
        except (OSError, UnboundLocalError):
            pass
        return False

    if _play_audio_file(audio_path):
        return True

    try:
        Path(audio_path).unlink(missing_ok=True)
    except OSError:
        pass
    return False


def _speak_with_google_tts(message: str) -> bool:
    try:
        from google.cloud import texttospeech
    except ImportError:
        return False

    try:
        client = texttospeech.TextToSpeechClient()
        voice_options = {
            "language_code": os.getenv("SUPERPOS_GOOGLE_TTS_LANGUAGE_CODE", "vi-VN").strip() or "vi-VN",
        }
        voice_name = os.getenv("SUPERPOS_GOOGLE_TTS_VOICE", "").strip()
        if voice_name:
            voice_options["name"] = voice_name

        response = client.synthesize_speech(
            input=texttospeech.SynthesisInput(text=message),
            voice=texttospeech.VoiceSelectionParams(**voice_options),
            audio_config=texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=_float_env("SUPERPOS_GOOGLE_TTS_SPEAKING_RATE", 0.95),
                pitch=_float_env("SUPERPOS_GOOGLE_TTS_PITCH", 0.0),
            ),
        )
    except (OSError, RuntimeError, ValueError) as exc:
        logger.debug("Google TTS không tạo được audio: %s", exc)
        return False

    try:
        fd, audio_path = tempfile.mkstemp(prefix="superpos-payment-", suffix=".mp3")
        with os.fdopen(fd, "wb") as file:
            file.write(response.audio_content)
    except OSError:
        return False

    if _play_audio_file(audio_path):
        return True

    try:
        Path(audio_path).unlink(missing_ok=True)
    except OSError:
        pass
    return False


def _float_env(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default


def _play_audio_file(audio_path: str) -> bool:
    if sys.platform != "win32":
        return False

    escaped_path = _escape_powershell_single_quoted(audio_path)
    command = (
        "Add-Type -AssemblyName presentationCore; "
        "$player = New-Object System.Windows.Media.MediaPlayer; "
        f"$path = '{escaped_path}'; "
        "$player.Open([Uri]::new($path)); "
        "$player.Volume = 1; "
        "$player.Play(); "
        "$timeout = [DateTime]::Now.AddSeconds(20); "
        "while ([DateTime]::Now -lt $timeout) { "
        "if ($player.NaturalDuration.HasTimeSpan -and "
        "$player.Position -ge $player.NaturalDuration.TimeSpan) { break } "
        "Start-Sleep -Milliseconds 100 "
        "} "
        "$player.Close(); "
        "Remove-Item -LiteralPath $path -ErrorAction SilentlyContinue"
    )

    return _run_hidden_powershell(command)


def _speak_with_windows_sapi(message: str) -> bool:
    if sys.platform != "win32":
        return False

    command = (
        "$speaker = New-Object -ComObject SAPI.SpVoice; "
        "$speaker.Volume = 100; "
        "$speaker.Rate = 0; "
        "$preferredVoice = $env:SUPERPOS_TTS_VOICE; "
        "if ($preferredVoice) { try { $speaker.SelectVoice($preferredVoice) } catch {} } "
        "if (-not $preferredVoice) { "
        "foreach ($voice in $speaker.GetVoices()) { "
        "$desc = $voice.GetDescription(); "
        "if ($desc -match 'Vietnamese|Viet Nam|Vietnam|Hoai|An|Nam') { "
        "$speaker.Voice = $voice; break "
        "} "
        "} "
        "} "
        f"$speaker.Speak('{_escape_powershell_single_quoted(message)}') | Out-Null"
    )

    return _run_hidden_powershell(command)


def _run_hidden_powershell(command: str) -> bool:
    if sys.platform != "win32":
        return False

    startupinfo = subprocess.STARTUPINFO()
    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    try:
        subprocess.Popen(
            [
                "powershell",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-Command",
                command,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            startupinfo=startupinfo,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    except OSError:
        return False
    return True


def _format_vnd_for_speech(amount: Any) -> str:
    value = _to_int_vnd(amount)
    if value <= 0:
        return "không đồng"

    return f"{_number_to_vietnamese(value)} đồng"


def _number_to_vietnamese(value: int) -> str:
    units = [
        (1_000_000_000, "tỷ"),
        (1_000_000, "triệu"),
        (1_000, "nghìn"),
        (1, ""),
    ]

    parts: list[str] = []
    remainder = value
    has_previous_group = False
    for unit_value, unit_name in units:
        group, remainder = divmod(remainder, unit_value)
        if group == 0:
            continue
        show_zero_hundreds = has_previous_group and group < 100
        group_text = _three_digits_to_vietnamese(group, show_zero_hundreds)
        parts.append(f"{group_text} {unit_name}".strip())
        has_previous_group = True
    return " ".join(parts)


def _three_digits_to_vietnamese(value: int, show_zero_hundreds: bool = False) -> str:
    digits = [
        "không",
        "một",
        "hai",
        "ba",
        "bốn",
        "năm",
        "sáu",
        "bảy",
        "tám",
        "chín",
    ]
    hundreds, remainder = divmod(value, 100)
    tens, ones = divmod(remainder, 10)

    parts: list[str] = []
    if hundreds:
        parts.extend([digits[hundreds], "trăm"])
    elif show_zero_hundreds and (tens or ones):
        parts.extend(["không", "trăm"])

    if tens == 0:
        if ones:
            if parts:
                parts.append("lẻ")
            parts.append(digits[ones])
    elif tens == 1:
        parts.append("mười")
        if ones:
            parts.append(_unit_after_ten(ones, tens))
    else:
        parts.extend([digits[tens], "mươi"])
        if ones:
            parts.append(_unit_after_ten(ones, tens))

    return " ".join(parts)


def _unit_after_ten(ones: int, tens: int) -> str:
    if ones == 1 and tens > 1:
        return "mốt"
    if ones == 4 and tens > 1:
        return "tư"
    if ones == 5:
        return "lăm"
    return [
        "không",
        "một",
        "hai",
        "ba",
        "bốn",
        "năm",
        "sáu",
        "bảy",
        "tám",
        "chín",
    ][ones]


def _to_int_vnd(amount: Any) -> int:
    try:
        return max(0, int(Decimal(str(amount or 0))))
    except (InvalidOperation, TypeError, ValueError):
        return 0


def _escape_powershell_single_quoted(value: str) -> str:
    return value.replace("'", "''")
