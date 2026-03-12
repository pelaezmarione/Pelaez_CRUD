from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Book
import xml.etree.ElementTree as ET


def xml_response(data, status=200):
    return HttpResponse(data, content_type='application/xml', status=status)


def book_to_xml(book):
    root = ET.Element("book")
    ET.SubElement(root, "id").text = str(book.id)
    ET.SubElement(root, "title").text = book.title
    ET.SubElement(root, "author").text = book.author
    ET.SubElement(root, "price").text = str(book.price)
    return ET.tostring(root, encoding="unicode")


def books_to_xml(books):
    root = ET.Element("books")
    for book in books:
        book_el = ET.SubElement(root, "book")
        ET.SubElement(book_el, "id").text = str(book.id)
        ET.SubElement(book_el, "title").text = book.title
        ET.SubElement(book_el, "author").text = book.author
        ET.SubElement(book_el, "price").text = str(book.price)
    return ET.tostring(root, encoding="unicode")


def error_xml(message):
    root = ET.Element("error")
    ET.SubElement(root, "message").text = message
    return ET.tostring(root, encoding="unicode")


@csrf_exempt
def create_book(request):
    if request.method != "POST":
        return xml_response(error_xml("Only POST method allowed"), status=405)

    try:
        root = ET.fromstring(request.body)
        title = root.find("title").text
        author = root.find("author").text
        price = root.find("price").text

        book = Book.objects.create(
            title=title,
            author=author,
            price=price
        )

        return xml_response(book_to_xml(book), status=201)

    except Exception as e:
        return xml_response(error_xml(str(e)), status=400)


def get_all_books(request):
    if request.method != "GET":
        return xml_response(error_xml("Only GET method allowed"), status=405)

    books = Book.objects.all()
    return xml_response(books_to_xml(books))


def get_book(request, book_id):
    if request.method != "GET":
        return xml_response(error_xml("Only GET method allowed"), status=405)

    try:
        book = Book.objects.get(id=book_id)
        return xml_response(book_to_xml(book))
    except Book.DoesNotExist:
        return xml_response(error_xml("Book not found"), status=404)


@csrf_exempt
def update_book(request, book_id):
    if request.method != "PUT":
        return xml_response(error_xml("Only PUT method allowed"), status=405)

    try:
        book = Book.objects.get(id=book_id)
        root = ET.fromstring(request.body)

        title = root.find("title")
        author = root.find("author")
        price = root.find("price")

        if title is not None:
            book.title = title.text
        if author is not None:
            book.author = author.text
        if price is not None:
            book.price = price.text

        book.save()
        return xml_response(book_to_xml(book))

    except Book.DoesNotExist:
        return xml_response(error_xml("Book not found"), status=404)
    except Exception as e:
        return xml_response(error_xml(str(e)), status=400)


@csrf_exempt
def delete_book(request, book_id):
    if request.method != "DELETE":
        return xml_response(error_xml("Only DELETE method allowed"), status=405)

    try:
        book = Book.objects.get(id=book_id)
        book.delete()

        root = ET.Element("message")
        root.text = "Book deleted successfully"
        return xml_response(ET.tostring(root, encoding="unicode"))

    except Book.DoesNotExist:
        return xml_response(error_xml("Book not found"), status=404)