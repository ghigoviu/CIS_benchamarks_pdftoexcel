import fitz

def delete_pages(input_file, output_file, start=0, end=40):
    # Opening the PDF file and creating a handle for it
    file_handle = fitz.open(input_file)

    # Passing the variable as an argument
    file_handle.delete_pages(start, end)
    #file_handle.delete_pages(start2, end2)

    # Saving the file
    file_handle.save(output_file)
    file_handle.close()