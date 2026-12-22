
import pymupdf
import pytest

from extraction.file_validator import (
    validate_file,
    FileValidationError,
)


def create_test_pdf(page_count=1, password=None):
    document = pymupdf.open()

    for _ in range(page_count):
        document.new_page()

    if password:
        return document.tobytes(
            encryption=pymupdf.PDF_ENCRYPT_AES_256,
            owner_pw=password,
            user_pw=password,
        )

    return document.tobytes()


def test_valid_pdf():
    result = validate_file(create_test_pdf())

    assert result["mime_type"] == "application/pdf"
    assert result["pages"] == 1


def test_empty_file_is_rejected():
    with pytest.raises(FileValidationError) as error:
        validate_file(b"")

    assert error.value.code == "UNSUPPORTED_FILE_TYPE"


def test_unsupported_file_is_rejected():
    with pytest.raises(FileValidationError) as error:
        validate_file(b"not a supported document")

    assert error.value.code == "UNSUPPORTED_FILE_TYPE"


def test_file_too_large():
    data = b"%PDF-" + b"0" * (10 * 1024 * 1024)

    with pytest.raises(FileValidationError) as error:
        validate_file(data)

    assert error.value.code == "FILE_TOO_LARGE"


def test_too_many_pdf_pages():
    with pytest.raises(FileValidationError) as error:
        validate_file(create_test_pdf(page_count=11))

    assert error.value.code == "TOO_MANY_PAGES"


def test_corrupted_pdf():
    with pytest.raises(FileValidationError) as error:
        validate_file(b"%PDF-this-is-corrupted")

    assert error.value.code == "PDF_CORRUPTED"


def test_password_protected_pdf():
    encrypted_pdf = create_test_pdf(password="test123")

    with pytest.raises(FileValidationError) as error:
        validate_file(encrypted_pdf)

    assert error.value.code == "PDF_PASSWORD_PROTECTED"
