
import uvicorn


if __name__ == "__main__":
    # app path is in src folder we have app file name which contain app as application name
    uvicorn.run(app="src.app:app", host="0.0.0.0", port=8000, reload=True)